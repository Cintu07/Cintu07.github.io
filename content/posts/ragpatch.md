---
title: ragpatch, finding a model's circuits in a few big passes instead of 140 small ones
date: 2026-12-08
description: the code the mib benchmark uses to find which parts of a language model do a task takes 29.0 s on gpt2 small on my laptop. ragpatch gets the same scores in 2.60 s. why the original is slow, the six changes, and what i got wrong on the way.
tags: interpretability, ai safety, pytorch, gpu
---
ragpatch is a program i wrote that makes one job in interpretability research faster. the job is finding a circuit, the small part of a language model that does one task, by giving every connection inside the model a score for how much the task depends on it. the standard code for that, the one the mib benchmark uses, takes 29.0 s to score gpt2 small on one task on my laptop. ragpatch gives the same scores in 2.60 s.

it runs on my laptop's graphics card, an rtx 5060 with 8 gb of memory. across two models and two tasks it's 4.6x to 11.2x faster. none of the math changes, and tests hold every score to the original within a relative 1e-9. most of the speed comes from one thing, running a few big passes through the model instead of 140 small ones.

![the same 100 examples, gpt2 small on ioi. the original runs 140 small passes, ragpatch runs 5 big ones](/assets/img/ragpatch/passes.svg)

## what a circuit is

a language model is a stack of layers. each layer has attention heads, which move information between the words of the prompt, and an mlp, which works on each word by itself. everything a layer computes is added to one running total called the residual stream, and every later part reads from that total. so every part of the model is connected to every part after it.

you can draw that as a graph. the nodes are the input, every attention head, every mlp and the output. an edge goes from each node to each later node. an attention head reads its input three times, as a query, a key and a value, so it gets three separate edges from every node before it.

![a two layer model drawn as a graph. a circuit is the few edges a task actually uses](/assets/img/ragpatch/graph.svg)

most of those edges don't matter for any one task, and a circuit is the few that do. the task in most of this post is ioi, indirect object identification. the model gets a sentence like "when mary and john went to the store, john gave a drink to" and should say mary. earlier work found heads that notice which name came up twice and heads that copy the other name to the output. the edges between heads like those make up the ioi circuit.

## scoring an edge

the exact way to measure one edge is to break it and watch. you write a corrupted prompt, a near copy of the sentence where the answer should be different, and run it. then you run the clean prompt again, but feed in what the corrupted run sent along that one edge. if the model gets much worse at saying mary, the edge mattered. that's called patching, and it costs a run of the model for every edge. a model has thousands of edges, so it's slow.

attribution patching guesses the same answer with calculus. it runs the clean prompt, the corrupted prompt and one backward pass, the step that works out gradients during training. the score of an edge is the difference between what the corrupted and the clean run sent along it, times the gradient where it arrives. a gradient says how much the output would move if that input moved a little, so difference times gradient is a first guess at what the swap would do.

that guess goes wrong when the output curves between the clean and the corrupted run. integrated gradients fixes it by taking the gradient at several points on a straight line between the corrupted and the clean input, and averaging them. here that's 5 points, called ig steps. the difference stays the same, and only the gradient is averaged.

![one edge's score. the difference comes from two plain runs, and the gradient is averaged over 5 points between them](/assets/img/ragpatch/score.svg)

the whole method is eap ig, edge attribution patching with integrated gradients. [mib](https://arxiv.org/abs/2504.13151), the mechanistic interpretability benchmark, uses it in its circuit track to compare ways of finding circuits on fixed models and tasks, and the variant here is called `EAP-IG-inputs`.

## why the original is slow

the original code takes the 100 examples in batches of 5. each batch gets 2 passes that record the clean and the corrupted activations, then 5 passes forward and backward, one for each ig step. that's 7 passes for each of 20 batches, so 140 passes. the scoring happens inside 49 backward hooks, small functions pytorch calls when a gradient reaches a tensor. so every one of those passes also does the multiplying as the gradients come in.

on this card the time follows the number of passes far more than their size. so the fix should be fewer, bigger passes, and the thing that stops that is memory. putting all 5 steps for just 5 examples into one pass already needs 6.5 gb, and the card has 8. past about 6.3 gb it doesn't crash. it starts borrowing the laptop's normal memory instead, with no warning, and one run went from 3 s to 82 s when that happened.

four things fill that memory, and the scores need none of them.

the first is copies. the mib setup asks transformerlens, the library that runs the model, to give every head its own copy of the residual stream for its query, its key and its value, so each one can get its own gradient. on gpt2 that's 36 copies per layer, all kept for the backward pass.

the second is a temporary. transformerlens builds each head's output with a broadcast multiply, `(z * w).sum(-2)`, and the result it builds before the sum is 64 times the size of the answer.

the last two are work nobody reads. every weight in the model has `requires_grad` on, so every backward pass also works out gradients for the weights, and the scores never look at them. and the model computes its output scores, the logits, at every position in the prompt, though the metric only reads the last one. for qwen that's a row 151936 wide at every position.

## the idea

the scores need one summed gradient for each node input, and nothing in the math says that sum has to be built 5 examples at a time. so ragpatch moves the scoring to after the backward pass, cuts the memory each pass wastes, and then spends what it saved on a few big passes. there are six changes, and each one keeps the math the same. the numbers in the next sections come from adding them one at a time to gpt2 on ioi.

## adding up first, multiplying once

the original multiplies inside the backward hooks, so it scores in all 5 step passes of every batch. but the difference doesn't change from step to step. only the gradient does. so the 5 gradients can be added up first and multiplied once.

```text
sum over steps k of (diff * grad_k)  =  diff * (sum over steps k of grad_k)
```

in ragpatch the hooks only add each gradient into a buffer. after the backward pass, one contraction, a big multiply and sum over every example and position, scores every edge at once. because the gradients pile up in one buffer, this change also lets all 5 steps share a single pass. on gpt2 ioi the time went from 28.78 s to 10.77 s. memory went the other way, from 2.3 gb to 6.5 gb, because all 5 steps are now held at once.

![the original scores inside every one of the 5 step passes. ragpatch adds the gradients up and scores once](/assets/img/ragpatch/defer.svg)

## attention in one piece

i found the 64x temporary when a run crashed trying to allocate 5.27 gb in one go. it comes from building every head's output on its own. a normal forward pass does that with one matrix multiply over all the heads together, the fused output projection, so ragpatch runs attention that way. the output of each head, which the scores do need, gets rebuilt from `hook_z`, each head's result just before that projection, with one einsum. 10.77 s became 8.56 s, and 6.5 gb became 4.3 gb.

## one residual stream instead of 36 copies

the 36 copies per layer are there so each head's query, key and value can get their own gradient. but that gradient can be worked out directly. the copy for head h's query feeds exactly one thing, the norm and then head h's slice of the query weights, `W_Q[h]`. so its gradient is the norm's backward applied to `dq_h` times `W_Q[h]` transposed. `dq_h` is the gradient at head h's query, which the backward pass has anyway, and the norm's backward is the rule that turns a gradient at the norm's output into one at its input.

every copy holds the same residual stream, so that rule is the same for every head. ragpatch applies it to each head's gradient in turn and makes no copies at all. keys and values work the same way. the rule has a closed form for both norms here, gpt2's `LayerNormPre` and qwen's `RMSNormPre`, and it's exact for any eps.

![36 copies held for the backward pass, or one residual stream and a formula](/assets/img/ragpatch/copies.svg)

memory fell to 2.8 gb. the time went up a little, to 9.04 s at 5 examples a pass. that's fine, because this change was never about time at this size. it's about the memory the last change needs.

## no weight gradients, one row of logits

the next two cuts remove work nobody reads. ragpatch turns `requires_grad` off on every weight. gradients still flow through every activation, and the scores only read those, so 9.04 s became 8.54 s and 2.8 gb became 2.0 gb. then it computes logits only at the last position, the one the metric reads. on gpt2 that's 8.42 s and 1.7 gb. the saving grows with the vocabulary, which is why it matters more on qwen.

## passes sized by measuring

after those five changes the engine peaks at 1.7 gb with 5 examples a pass, so there's room for far bigger passes. the size has to be measured, though. a fixed batch size is either too small to help, or big enough that a long prompt pushes it over the 6.3 gb line.

so ragpatch runs the 4 longest prompts first as a probe and measures how much memory each token costs, all 5 steps included. on gpt2 ioi that's 9.6 mb per token. then it sorts the rest by length, so prompts of about the same length share a pass, and fills each pass to 80% of the free memory. on gpt2 ioi the passes hold 4, 21, 23, 26 and 26 examples, five where the original had twenty batches, and only 5.3% of the tokens are padding.

![a probe pass measures the cost of a token, then the rest are packed by length up to 80% of free memory](/assets/img/ragpatch/pack.svg)

each of those passes runs the corrupted prompts, then the clean ones, then one forward and backward with all 5 steps stacked. that took the time down to 2.53 s. memory rose to 3.9 gb, still well under the line where the card starts borrowing.

## how much each change bought

this is the whole ablation, gpt2 on ioi with the laptop in performance mode, one change added per row.

| engine | time (s) | memory (gb) |
|---|---|---|
| reference | 28.78 | 2.3 |
| + adding up first | 10.77 | 6.5 |
| + attention in one piece | 8.56 | 4.3 |
| + no residual copies | 9.04 | 2.8 |
| + no weight gradients | 8.54 | 2.0 |
| + last position logits | 8.42 | 1.7 |
| + passes sized by measuring | 2.53 | 3.9 |

![time and memory as each change goes in. the middle rows buy memory, and the last row turns it into speed](/assets/img/ragpatch/ablation.svg)

the table turns twice. the first change makes the first big cut in time, and since it runs all 5 steps in one pass it's also the memory peak. the next four barely move the time at 5 examples a pass, but each one cuts memory. the last one spends that memory on big passes, and that's where most of the speed comes from. in this run it ends at 11.4x over the reference. the ablation is its own set of runs, so its reference took 28.78 s where the results below have 29.0 s.

## the results

ragpatch is faster on all four cells, a cell being one model on one task. the second task is mcqa, multiple choice question answering, and the second model is qwen2.5 0.5b, about four times the size of gpt2 small, at 500m parameters against 124m. each number is the median of 3 runs, every engine in a fresh process and the runs interleaved, with the laptop in performance mode, where the gpu runs at about 2.8 ghz and 75 w. every cell uses 100 examples and 5 ig steps, and the reference uses its batch size of 5.

| cell | reference (s) | ragpatch (s) | speedup |
|---|---|---|---|
| gpt2 small, ioi | 29.0 | 2.60 | 11.2x |
| gpt2 small, mcqa | 27.9 | 4.08 | 6.8x |
| qwen2.5 0.5b, ioi | 76.0 | 9.61 | 7.9x |
| qwen2.5 0.5b, mcqa | 72.3 | 15.79 | 4.6x |

![reference and ragpatch on all four cells](/assets/img/ragpatch/cells.svg)

both models gain more on ioi than on mcqa, and gpt2 gains more than qwen on both tasks. the card is the same 8 gb rtx 5060 laptop gpu throughout, on torch 2.11 and transformerlens 3.9.0.

## checking the scores are the same

every change is either an identity or a computation whose result the scores never read, so the scores should match to rounding. the tests check that. they build two tiny random transformers in float64, one shaped like gpt2 and one like qwen, with rmsnorm, grouped query attention, rotary embeddings and a gated mlp. every edge score from ragpatch has to match the eap ig reference loop within a relative 1e-9. all 34 tests pass.

on the real gpt2 the largest difference from the reference is 2.4e-07, and the cosine between the two sets of scores is 1.000002, which is 1 up to rounding.

qwen runs in bf16, a 16 bit format where two correct engines never agree exactly. so i checked both against an fp32 run of the same sum. against that run the reference is off by 4.6% on ioi and 7.4% on mcqa. ragpatch is off by 4.2% and 6.2%, a little closer to fp32 on both.

## what i got wrong

the day before ragpatch, my best was 1.32x, from an earlier engine i called folded. the first number that engine gave me was 2.16x, from one run. when i repeated it, it was 1.32x. that's why the results above are medians of 3.

i first guessed the scoring itself was the slow part, and estimated more than a terabyte of memory reads for it. when i redid the math it came to about 100 gb, nowhere near enough to explain the time. the profile put the time in the many small passes, and the ablation above agrees with it.

bf16 caught me once. my engine rounded the 5 step positions to bf16, so 0.6 became 0.6016, while the reference works them out in fp32. i fixed that, the fix broke float64, and the float64 tests caught it.

one night the laptop throttled, and the memory clock sat at 405 mhz under full load. the reference took 53.0 s that night instead of 29.0 s, and ragpatch took 3.72 s instead of 2.60 s. throttling hurts many small passes more than a few big ones, so that night showed 14.3x. i quote 11.2x because it's the smaller of the two. one earlier session also ran the reference at 16.4 s, before ragpatch existed, so i don't know the ratio there, and it may be smaller.

on the side i tried [relevance patching](https://arxiv.org/abs/2508.21258), a newer method that gets its scores a different way. on gpt2 ioi it looked like it matched the exact effects with a correlation of 0.997. that was one node. mlp0 has an exact effect of 4.33 against under 0.25 everywhere else, so that one node set the whole correlation. across three cells the results were mixed.

## what's not done

every number here comes from one consumer laptop gpu and two small models. llama3 8b doesn't fit on this card at all. only `EAP-IG-inputs` with patching is covered, and the mib leaderboard entry isn't confirmed publicly yet.

## using it

`ragpatch.attribute` takes the same arguments as `eap.attribute.attribute`, so it drops in where the reference call was.

```python
# reference
eap.attribute.attribute(model, graph, dataloader, metric, "EAP-IG-inputs", ig_steps=5)

# ragpatch
ragpatch.attribute(model, graph, dataloader, metric, "EAP-IG-inputs", ig_steps=5)
```

a real check on gpt2 ioi through that call took 52.35 s with the reference and 3.53 s with ragpatch, with the same scores. the code and every result file are on [github](https://github.com/Cintu07/ragpatch).
