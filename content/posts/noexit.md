---
title: i put a whole llm decode in one cuda launch
date: 2026-12-26
description: noexit runs every layer, the moe router and the pick of the next token inside one cuda launch that never exits. 1.14x faster than vllm on my rtx 5060 laptop, how it works and what went wrong on the way.
tags: cuda, gpu, inference, llm, moe
---
noexit is a cuda kernel that generates text with a language model and never exits. one launch runs every layer of the model, picks the next token, feeds it back in and keeps going, for as many tokens as you ask for. on my laptop, an rtx 5060 with 8 gb, it runs qwen3-0.6b at 4.00 ms per token. vllm runs the same model at 4.57 ms. it also runs granite-3.1-1b-a400m, a mixture of experts model, at 3.25 ms per token, where vllm takes 3.69 ms.

to see why 4.00 ms is good, and how much better it could get, it helps to count what the gpu does for one token.

qwen3-0.6b has 28 layers, and each layer has four weight matrices. the qkv projection is 4096 by 1024, the output projection (o proj) is 1024 by 2048, the mlp up projection is 6144 by 1024 and the mlp down projection is 1024 by 3072. that is 15.7 million weights per layer and 440 million over all 28. after the last layer comes one more matrix, the lm head, 151,936 by 1024. it gives every word in the vocabulary a score, and the next token is the word with the highest score.

so one token touches 596 million weights. each one is a bf16 number, which is 2 bytes, so that is 1.19 gb. when you generate for one request at a time, which is called batch 1, each weight is used exactly once per token. it gets multiplied by one number of the input and added to a sum, and then it is not needed again until the next token.

that is the whole problem with batch 1. for every token the gpu has to bring 1.19 gb from its memory into its cores, and for every 2 bytes it brings in, it does one multiply and one add. the math is cheap and the reading is not. i measured this card reading memory at 346 gb/s at best, so

1.19 gb / 346 gb/s = 3.44 ms

is the fastest a qwen3-0.6b token can be on this laptop with bf16 weights, as long as every token needs its own full read of the model. two things can get under that floor. 4 bit weights make the read smaller, and speculative decoding guesses a few tokens ahead and checks them all in one read. noexit does neither, and neither do the other engines in the table below.

the peak moves between 270 and 350 gb/s with the power state of the laptop, so i measure it right before every benchmark and keep all the numbers from one session.

now speed is one number, how much of the time per token is spent reading. noexit at 4.00 ms is at 3.44 / 4.00 = 86% of peak, and vllm at 4.57 ms is at 75%. these are all the engines i ran, 256 greedy tokens each.

| engine | ms/token | tokens/s | of peak | noexit faster by |
|---|---|---|---|---|
| noexit | 4.00 | 250 | 86% | |
| vllm 0.35.0, cuda graphs | 4.57 | 219 | 75% | 1.14x |
| llama.cpp, bf16 | 5.47 | 183 | 63% | 1.37x |
| transformers, torch.compile | 6.94 | 144 | 50% | 1.73x |
| transformers, eager | 36.12 | 28 | 10% | 9.03x |

the vllm row also tells you the most there is to win under the same rules, bf16 weights and one token per read. vllm takes 4.57 ms and the floor is 3.44 ms, so a perfect engine would be 4.57 / 3.44 = 1.33x faster than vllm. noexit is 1.14x faster. so the whole fight is over the 1.13 ms between vllm and the floor.

![ms per token on the rtx 5060 laptop, batch 1, all from one session](/assets/img/noexit/results.png)

## how it works

a normal engine runs a token as a chain of kernels, a kernel being one small gpu program. the qkv projection is one kernel, attention is the next, then o proj, then the mlp, then the next layer. a kernel ends only when all of its blocks have finished, and the next kernel starts loading its weights only after that. at every one of those boundaries the memory sits partly idle for a moment, while the slowest blocks of one kernel finish and the next kernel gets going. with one kernel per op that is 5 ops times 28 layers, at least 140 boundaries per token. cuda graphs, which vllm uses, remove the cost of the cpu launching each kernel, but the boundaries are still there.

![a normal engine runs one kernel per op, noexit runs one launch on all 26 sms](/assets/img/noexit/launches.png)

noexit has no boundaries. it starts one block on each of the 26 sms, the streaming multiprocessors a gpu is built from, and that block stays alive until the last token. for that to work the work has to be split between the sms ahead of time, and the sms need a way to tell each other when something is done.

**splitting the work.** before launching, python code turns the model into 26 lists of instructions, one per sm. every matrix is cut into pages of 16 kb, and a page always holds whole rows. take o proj, 1024 rows of 2048 weights. one row is 4 kb, so a page holds 4 rows. that makes 256 pages, and each sm gets a run of 9 or 10 of them. its instruction for that op says which layer, which pages, which counter to wait on first and which counter to bump when it is done. attention is split by kv head instead of by pages.

**counters instead of boundaries.** the mlp of layer 5 needs the whole output of o proj as its input, so no sm can start it until all 26 sms have finished their o proj pages. so each sm, when its pages are done, adds 1 to a counter in global memory. an sm that wants to start the mlp reads that counter in a loop until it says 26. on the next token the same counter has to reach 52, then 78, so a counter never needs a reset, and there is no point anywhere in the kernel where all the sms have to stop together. an sm only waits for the one thing it needs.

![sms signal each other through counters in global memory instead of a grid barrier](/assets/img/noexit/counters.png)

waiting less only helps if the memory keeps working while an sm does wait. that is the last part.

**one warp that only loads weights.** each block has 9 warps, groups of 32 threads. 8 of them do the math. the ninth one, the producer, does nothing but copy weight pages from global memory into a ring of five 16 kb slots in shared memory, the small fast memory inside each sm. it uses tma, a copy engine on newer nvidia gpus that moves a whole page with one instruction (`cp.async.bulk`). when a page lands, the math warps use it and give the slot back.

![one block per sm, a producer warp streams weight pages into a five page ring for eight math warps](/assets/img/noexit/block.png)

the producer can run ahead because which weights come next never depends on the input. its list says the order of every page it will ever load. so while the math warps sit on a counter, the producer is already loading the pages of the next op, often in the next layer. a wait stops the math and the reading keeps going.

the kernel can record a timestamp when every instruction starts waiting, starts working and ends. this is one qwen3-0.6b token drawn from that record, one row per sm, with gray for waiting. in a recorded step the sms spend 3.6% of their time waiting on a counter.

![one qwen3-0.6b decode step recorded inside the kernel, one row per sm](/assets/img/noexit/timeline.png)

the striped part is the 28 layers. the long block at the end is the lm head, a quarter of the step, because 155.6 million of the 596 million weights are in it. each sm scores its share of the vocabulary, and the last sm to finish, which it can tell from the counter, picks the highest score, writes the token and its embedding to memory, and the first layer of the next token starts. the cpu does nothing between tokens.

**experts.** granite-3.1-1b-a400m is a mixture of experts model. instead of one mlp per layer it has 32 small ones, called experts, and a router, a small matrix that gives each expert a score for the current token. the token only goes through the 8 experts with the highest scores. that breaks the producer, because now which pages to load does depend on the input. nobody knows which 8 experts to read until the router has run.

in noexit every sm runs the router itself. the router weights are 64 kb and mostly stay in l2 cache, and i would rather have 26 sms compute the same small thing than have 25 of them wait on a counter for one. one warp picks the top 8 and tells the producer, which starts loading pages of those 8 experts. while the router runs the producer has nothing to load, so it pulls the next layer attention weights into l2 cache, up to 160 kb per sm. that took granite from 3.237 to 3.163 ms.

![every sm runs the router itself, then its producer loads the 8 chosen experts](/assets/img/noexit/moe.png)

routing still costs time. a test build with fixed experts and no router was 6% faster, and that is most of why granite gets 76% of peak while qwen3-0.6b gets 86%.

| engine | ms/token | tokens/s | of peak | noexit faster by |
|---|---|---|---|---|
| noexit | 3.25 | 308 | 76% | |
| vllm 0.35.0, cuda graphs, triton moe | 3.69 | 271 | 67% | 1.14x |
| llama.cpp, bf16 | 4.08 | 245 | 60% | 1.26x |
| transformers, torch.compile | 6.60 | 152 | 37% | 2.03x |
| transformers, eager | 31.92 | 31 | 8% | 9.83x |

## checking it

a faster engine is useless if it computes something else. `noexit/reference.py` is a plain pytorch version of the same models with the same precision, bf16 weights and kv cache and fp32 for everything else. on qwen3-0.6b noexit produces exactly the same tokens. the same instruction lists can also run on a single block, where nothing can race, and the tests require the 26 sm run to give bit identical logits to it.

granite was harder. its tokens matched the reference for a few dozen steps and then went a different way. i thought it was a bug in the expert code, and it was rounding. the kernel adds up k and v in a different order than pytorch, so once in a while a value rounds to the next bf16 number over. that moves later router scores by about 1e-3, and granite has routers where the 8th and 9th best experts are closer than that. one expert flips, and from then on the two runs compute different things.

so the moe test replays the kernel run inside the reference. it loads the kv cache the kernel wrote, uses the experts the kernel picked, and checks every step. over 55 granite positions the router scores agree to 2e-6, the final logits to 9e-6, and the reference picks the same experts in all 1320 routings.

## what went wrong

the first expert down pass was the slowest stage on granite, at 255 gb/s. a page held rows from all 8 chosen experts, so the producer had to load it as 128 separate copies of 1 kb. making every page come from one expert made it one copy and 282 gb/s. together with dropping a block barrier the math warps hit after every page, that took granite from 3.64 to 3.32 ms per token.

later a rewrite of the math loop made qwen3-0.6b 13% slower. i had moved the part of the input each warp needs into registers. at 288 threads per block the compiler allows 168 registers per thread, so some of it spilled to local memory, which is off chip and slow. reading it from shared memory again fixed it.

i also tried letting the producer prefetch further ahead into l2 all the time, outside the routing wait too. it was 2 to 12% slower, so i took it out.

the vllm baseline was work too. the default vllm moe kernel on this gpu compiles itself on first use, and that compile ran wsl out of its 7 gb of memory twice, so the granite vllm number uses its triton moe kernel.

noexit only does batch 1 with greedy decoding, and only with bf16 weights, so if you are serving more than one person at a time, use vllm. it is tested on these two models only, every matrix has to be 512 or a multiple of 1024 wide and at most 4096, and it has only ever run on this one laptop. the code and every benchmark are at github.com/cintu07/noexit.
