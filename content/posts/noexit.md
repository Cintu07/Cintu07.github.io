---
title: i put a whole llm decode in one cuda launch
date: 2026-12-26
description: noexit runs every layer, the moe router and the pick of the next token inside one cuda launch that never exits. 1.14x faster than vllm on my rtx 5060 laptop, how it works and what went wrong on the way.
tags: cuda, gpu, inference, llm, moe
---
noexit is a cuda kernel that runs a whole llm decode step and does not exit. every layer, attention, the moe router and the experts, and picking the next token all happen inside one launch, and then it starts on the next token without going back to the cpu. on my rtx 5060 laptop it does qwen3-0.6b at 4.00 ms a token and granite-3.1-1b-a400m at 3.25 ms, which is 1.14x faster than vllm with cuda graphs on both.

below is how it works and the stuff that went wrong on the way. you need to know roughly what a gpu is and that is about it.

## every token reads the whole model

at batch 1, so one request at a time, making a token means multiplying every weight matrix in the model by one vector. each weight gets loaded from memory, used for like two math ops, and then nobody touches it until the next token. so the gpu spends almost all of that time reading.

qwen3-0.6b is 1.19 gb of bf16 weights, bf16 being a 16 bit number format. my card reads memory at 346 gb/s at best. i measure that with a dumb streaming kernel right before every benchmark, because on this laptop it moves between 270 and 350 gb/s depending on what the power state feels like that minute. 1.19 gb at 346 gb/s is 3.44 ms, and nothing can make a qwen token faster than that on this card. so the only score that matters is how close you get, and i write it as share of peak.

## vllm is already at 75%

normal engines run a token as a chain of kernels, a kernel being one gpu program. qkv projection, attention, output projection, mlp, then the next layer and the same again. every kernel has to finish across the whole gpu before the next one starts, and at each of those handoffs the memory kinda idles for a moment while the last blocks of one kernel finish and the blocks of the next kernel start loading. cuda graphs, which vllm uses, get rid of the cpu cost of launching all those kernels. the handoffs are still there.

![a normal engine runs one kernel per op, noexit runs one launch on all 26 sms](/assets/img/noexit/launches.png)

on qwen3-0.6b on this card vllm reads at 75% of peak. llama.cpp gets 63%, transformers with torch.compile 50% and plain transformers 10%.

vllm is good. at 75% the most anyone can beat it by here is 1.33x, since you cannot read faster than 100%. so 1.14x looks small, and it is, but it is 1.14 out of a possible 1.33.

## never stop

the idea is one kernel with one block per sm, running the entire decode. a gpu is built out of sms, streaming multiprocessors, and this card has 26. instead of kernel boundaries the sms wait on counters, so an sm only stalls when the exact thing it needs is not done yet, and the rest keep going.

## 26 to do lists

before launching, python on the host turns the model into 26 instruction lists, one per sm (`noexit/schedule.py`). every matrix gets cut into pages of whole rows and the pages get dealt out evenly. attention gets split by kv head and by chunks of the sequence. each entry says what op, which rows, what counter to wait on and what counter to bump when it is done.

the lists are in dataflow order. if sm 4 waits on sm 9, sm 9 always reaches that work before anything that could be waiting on sm 4, and that is what keeps it from deadlocking. i did not trust myself on that, so there is a cpu test that simulates the schedule for both models on every sm count from 1 to 40.

## counters, no grid barrier

when an sm finishes a piece of work it does a memory fence and an atomic add on a counter in global memory. an sm that needs that work spins on the counter until it hits `(step + 1) * n`, n being how many pieces feed it. counters only ever go up, nothing gets reset in the middle of a launch, and there is no grid wide barrier anywhere in the kernel.

![sms signal each other through counters in global memory instead of a grid barrier](/assets/img/noexit/counters.png)

so the sms drift apart. one that finished its share of the output projection early just moves to its next entry and waits there for the counter it actually needs. in a recorded qwen step the sms spend 3.6% of their time waiting, 3.3% on granite.

## one warp that only fetches weights

each block is 288 threads, 9 warps of 32. eight of them do math. the ninth is the producer, and really it is one thread of it, lane 0. it pulls weight pages from global memory into a ring of five 16 kb pages in shared memory, the small fast memory inside each sm, using tma (`cp.async.bulk`), the bulk copy hardware on newer nvidia gpus. mbarriers tell the math warps when a page has landed and tell the producer when a slot is free again.

![one block per sm, a producer warp streams weight pages into a five page ring for eight math warps](/assets/img/noexit/block.png)

the reason this works is that weight addresses never depend on the activations. the producer knows every page it will need for the whole token just from its list, so it keeps loading across ops and layers while the math warps sit on a counter. a counter wait stops the math and the memory keeps going, and the math was never the slow part.

i figured ring depth would matter a lot. it did not, 3, 4 and 5 pages ran within 0.6% of each other on qwen.

the math warps multiply bf16 weights by an fp32 input vector that sits in shared memory. if a row is split across warps, the last warp to finish adds the partial sums, always in the same order, so results do not depend on timing. the same instruction stream also runs on a single block where nothing can race, and the tests want bit identical logits between that and the 26 sm run.

## moe is where it gets annoying

granite-3.1-1b-a400m has 32 experts per layer and a router that picks 8 of them for every token. that breaks the producer idea above, because now which weights to load depends on the activations.

i just made every sm run the router itself. it is 64 kb of weights and mostly sits in l2 cache, and i would rather have 26 sms each do that than have 25 of them spin on a counter waiting for one. one warp gets the top 8 with warp shuffles and tells the producer which expert pages to start on.

the producer still has nothing to load while the router runs. so the first time it blocks on routing, it prefetches the next stuff that does not depend on routing, the attention projections of the next layer, into l2 (`cp.async.bulk.prefetch.L2`, up to 160 kb per sm). that took granite from 3.237 to 3.163 ms a token.

![every sm runs the router itself, then its producer loads the 8 chosen experts](/assets/img/noexit/moe.png)

each chosen expert writes into its own slot and whoever reads the residual next adds the 8 slots in a fixed order. no two sms ever add into the same row, so no float atomics, and the answer is the same every run.

routing still costs. a test build with fixed experts and no router was 6% faster, and that is most of why granite gets 76% of peak when qwen gets 86%. i have not fixed it.

## the gpu picks the next token

the last op is the lm head, which gives every vocab entry a score. each sm does its slice and packs (logit, index) into one integer, so argmax is just a max. the last sm to finish, which it knows from the counter, writes the next token and its embedding and the next step starts. no cpu in between. on qwen the lm head alone is a quarter of the step, 151,936 vocab entries will do that.

## numbers

everything is from one session because of the power state thing. 256 greedy tokens, batch 1, bf16 weights. llama.cpp is llama-bench `tg256` with every layer on the gpu.

qwen3-0.6b, 1.19 gb per token, peak 346 gb/s

| engine | ms/token | tokens/s | of peak | noexit faster by |
|---|---|---|---|---|
| noexit | 4.00 | 250 | 86% | |
| vllm 0.35.0, cuda graphs | 4.57 | 219 | 75% | 1.14x |
| llama.cpp, bf16 | 5.47 | 183 | 63% | 1.37x |
| transformers, torch.compile | 6.94 | 144 | 50% | 1.73x |
| transformers, eager | 36.12 | 28 | 10% | 9.03x |

granite-3.1-1b-a400m, 0.86 gb per token, peak 348 gb/s

| engine | ms/token | tokens/s | of peak | noexit faster by |
|---|---|---|---|---|
| noexit | 3.25 | 308 | 76% | |
| vllm 0.35.0, cuda graphs, triton moe | 3.69 | 271 | 67% | 1.14x |
| llama.cpp, bf16 | 4.08 | 245 | 60% | 1.26x |
| transformers, torch.compile | 6.60 | 152 | 37% | 2.03x |
| transformers, eager | 31.92 | 31 | 8% | 9.83x |

![ms per token on the rtx 5060 laptop, batch 1, all from one session](/assets/img/noexit/results.png)

## one step, sm by sm

nsight shows the whole kernel as one long bar, which tells you nothing. so the kernel can record `%globaltimer` when every instruction starts waiting, starts working and finishes. this is one qwen step from that, 3.92 ms, a row per sm, gray is waiting.

![one qwen3-0.6b decode step recorded inside the kernel, one row per sm](/assets/img/noexit/timeline.png)

you can see the 28 layers repeat and then the big lm head block at the end.

## granite drifts and it is not a bug

for checking there is `noexit/reference.py`, plain pytorch with the same precision, bf16 weights and kv cache and fp32 for the rest. qwen matches it token for token.

granite did not. the tokens matched for a few dozen steps and then went somewhere else, and my first guess was a bug in the expert code. it was not. the kernel adds up k and v in fp32 in a different order than pytorch, so once in a while a value rounds to the next bf16 over. that moves later router logits by about 1e-3, and granite has routers where the 8th and 9th expert are closer than that. one expert flips, and from there the two runs are just different runs.

i could have loosened tolerances until it passed but that hides real bugs. so the moe test replays the run of the kernel in the reference instead, same kv cache and same experts the kernel picked, and checks router logits to 1e-4, the top 8, k and v, and every token against the argmax. over 55 granite positions the router logits agree to 2e-6 and the final logits to 9e-6, and the reference picks the same experts in all 1320 routings.

## stuff that went wrong

expert down was the slowest thing on granite at first. a page had rows from all 8 chosen experts, so the producer loaded each 16 kb page as 128 separate 1 kb copies and the op ran at 255 gb/s. making every page come from one expert made it one copy and 282 gb/s. that change, plus dropping a block barrier the math warps used to hit after every page, took expert down from 788 to 698 us per step, expert up from 2024 to 1461 us, and granite from 3.64 to 3.32 ms a token.

then a rewrite of the math loop made qwen 13% slower. i had moved the input slice of each warp into registers, and at 288 threads the compiler caps you at 168 registers per thread, so part of it spilled to local memory, which is off chip and slow. moved it back to shared memory and it was fine.

i also tried letting the producer prefetch way further ahead into l2 all the time, outside the routing wait too. felt like free bandwidth. it was 2 to 12% slower, so that got reverted.

and the vllm baseline was its own little mess. the default vllm moe kernel on this gpu compiles itself on first use, and that compile ran wsl out of its 7 gb of ram twice, so granite on vllm uses the triton moe kernel instead.

## what it cannot do

batch 1 and greedy only, so if you are serving more than one person at a time, use vllm. bf16 weights only, no sampling and no quantization. tested on qwen3 and granite moe and nothing else. the inner dimension of every matrix has to be 512 or a multiple of 1024 up to 4096, because a page holds whole rows and the input vector lives in shared memory, so bigger models need a different split. it has only ever run on this one laptop gpu, ci compiles it for hopper but it has never run there. and windows kills any kernel that hogs the display gpu for 2 s, so `generate` launches at most 256 steps at a time and the kernel picks up where it left off.

## run it

it needs sm_90 or newer, the cuda toolkit and pytorch. this installs it, runs the tests, times it against transformers and draws a step like the one above.

```sh
pip install -e .[test]
python -m pytest tests
python bench/bench_decode.py --model Qwen/Qwen3-0.6B
python bench/timeline.py --model Qwen/Qwen3-0.6B --out step.png
```

the repo is github.com/cintu07/noexit, and the benchmarks are in `bench/` if you want to check my numbers on your own card.
