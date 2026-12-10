---
title: the engineering standard
date: 2026-12-10
description: what it takes to understand a problem before you build the fix. a tinygrad review i got wrong twice, a mirror polished to the wrong shape, a regex that took down a network, and the questions i want to be able to answer about my own work.
tags: engineering, performance, gpu, essay
cover: /assets/img/engineering-standard/photo-hubble-m100.jpg
---
> what are you actually willing to guarantee?

december 2026 / pavan

two months ago i was working on what looked like a small problem in tinygrad. buffers and scalar arguments had to be accepted in any order, on every backend that runs kernels.

my first solution passed all 120 orders of five arguments on the cpu, opencl and the amd mock. i was fairly confident in it. i had taken a lot of care to make sure the change worked without disturbing the interfaces every backend already used.

george hotz reviewed it and asked why there were still separate lists of buffers and arguments.

i had kept that separation on purpose, because changing every backend's call looked like more churn than any reviewer would accept. looking back, i had spent weeks working around the interface that caused most of the problem. the kernel already expects its arguments in one order. the rest of the system could just keep that order.

then came a second problem. on amd, a jitted kernel gave the right answer for its first two calls, and every replay after that reused an old scalar. ask for n = 3 and then n = 4, and both times you got the answer for n = 2. my 120 orders had passed because they tested where each argument went, and never how long a value lived across calls.

the whole review is still public in [pr #18649](https://github.com/tinygrad/tinygrad/pull/18649), including the parts where i got it wrong.

i think about that pr a lot. there were two separate holes in my understanding, and once i saw each one, the fix was small. what i want to work out is how to see holes like that before a reviewer has to point at them.

## where did the requirement come from?

say someone tells you a desktop application needs 300 mb of memory.

what needs 300 mb? the application? the framework it was built with? the processes the framework starts? how much of that memory holds anything the user cares about?

those are different problems, and most talk about optimization starts after all of them have been decided.

physical limits are easy to find. memory has a size and a bandwidth, communication takes time, and hardware does a fixed number of operations per second. software limits are more interesting, because somebody usually put them there. an allocator, an interface, an object layout or a compatibility promise can end up deciding how the whole application works. some of those choices are good. others outlive the reason they were made.

so i separate three things. what the machine requires, what the user requires, and what the existing implementation requires.

![three kinds of constraint. they come from different places, so the answer to can you change it is different for each](/assets/img/engineering-standard/constraints.png)

take a terminal with 100,000 lines of scrollback. at 80 bytes a line, the text alone is about 8 mb. no allocator will fit 8 mb of uncompressed text into 3 mb of memory.

but does all of the scrollback have to sit in memory? the user needs to be able to reach any line, and the renderer needs the lines on screen. that leaves plenty of room to store the rest some other way.

you could spend a month shrinking the overhead of each line object and still get less out of it than someone who asked why every line had to be resident in the first place.

limits outlive their reasons all the time. ibm's punched card from 1928 had 80 columns. the terminals that replaced cards showed 80 columns so old software kept working, and python's style guide still asks for lines under 79 characters. writing 68 instead of 1968 saved space on cards and in memory when both were expensive, and the habit lasted decades past its reason, until the year 2000 turned it into a bug.

![an 80 column punched card, this one used by a french telephone exchange. cc0](/assets/img/engineering-standard/photo-punch-card.jpg)

every dependency brings its author's assumptions along too, and most of them stay invisible until one fails.

![xkcd 2347, dependency, by randall munroe. cc by-nc 2.5, from xkcd.com/2347](/assets/img/engineering-standard/meme-xkcd-dependency.png)

the opposite mistake is just as real. the therac-25, a radiation therapy machine built from 1982, replaced the hardware locks of earlier models with software checks, and the software had race conditions. between 1985 and 1987 it gave at least six patients massive overdoses, some up to 250 times the normal dose. before you remove a constraint, find out what it was protecting.

this is also why i distrust performance arguments that start with a programming language. the language is rarely the decision that set the cost.

## the interface decides how much work exists

imagine a multiplayer game where clicking another player gives you the option to add them as a friend.

one version sends the player's username to the server. the server turns that name into an account, checks permissions and creates the friendship.

but the server already decided which players this client can see. it had everything it needed to point at that player inside the client's session. so why resolve the identity a second time?

a session local index could name an entry in a mapping that already exists. the server still checks the index, whether that mapping is still current, and whether you are allowed to do this. searching for a stranger by name stays its own feature.

![the same click as two contracts. the name version does four steps the slot version never needs. a sketch, not any real game's backend](/assets/img/engineering-standard/lookup.png)

the interesting part has little to do with whether an array beats a hash table. the original interface made the server rediscover something it already knew.

once you look at software this way, a lot of expensive problems start to look optional. why are we parsing data we serialized ourselves? why do we rediscover relationships every frame that change once a minute? why does this function take any string at all when its callers only ever pass four values?

there are good answers to all of those. i'd like to hear them before anyone starts optimizing the implementation.

and i like hash tables and abstractions fine. a dense index is great when you actually have a dense index. forcing a workload into your favourite data structure is no improvement.

![the distracted boyfriend, captioned for data structures. meme template via imgflip](/assets/img/engineering-standard/meme-distracted.jpg)

a small interface can delete work for everyone downstream. in 1973, in doug mcilroy's words "in one feverish night", ken thompson added pipes to unix. the next day people were chaining small programs into one-liners, because the contract between them was tiny, text in and text out.

when an interface changes, the work moves somewhere else. in the hyatt regency in kansas city, two walkways hung one above the other from long rods. during construction the steel fabricator proposed two shorter rods instead, with the lower walkway hanging from the upper one. that doubled the load on the nuts under the upper walkway, and the change was approved without the calculation that would have shown it. on 17 july 1981, during a dance in the lobby, both walkways fell. 114 people died.

![the hanger detail as designed and as built. the change doubled the load on the nuts under the upper walkway. a simplified sketch, not to scale](/assets/img/engineering-standard/hyatt.png)

at knight capital in 2012, new trading code reused a flag that used to switch on an old function called power peg. a technician missed one of the eight servers, power peg was still installed on it, and in about 45 minutes the firm lost $440 million. the meaning of a flag changed, and nothing checked that every server agreed on it.

![panik kalm panik, captioned for a deploy. meme template via imgflip](/assets/img/engineering-standard/meme-panik.jpg)

hyrum wright, an engineer at google, put the general rule well. with enough users of an api, every observable behaviour of it will be depended on by somebody, whatever the contract says.

![xkcd 1172, workflow, by randall munroe. cc by-nc 2.5, from xkcd.com/1172](/assets/img/engineering-standard/meme-xkcd-workflow.png)

## the gpu you paid for

take a made up gpu that does 100 tflop/s of arithmetic and reads 400 gb/s from memory.

now give it a workload that does one floating point operation for every 4 bytes it reads, with no reuse.

memory can feed it enough data for about 100 gflop/s. that is a thousandth of the arithmetic you paid for.

![a roofline for the made up gpu. left of the ridge, memory bandwidth sets the speed, and the example workload sits a thousand times below the arithmetic it paid for](/assets/img/engineering-standard/roofline.png)

and the gpu can look busy the whole time. `nvidia-smi` reports the share of time any kernel was running, so a kernel that spends all of that time waiting on memory still shows 100%.

![this is fine, captioned for gpus. meme template via imgflip](/assets/img/engineering-standard/meme-this-is-fine.jpg)

this is what makes the [flashattention paper](https://arxiv.org/abs/2205.14135) so good to read. the usual way to run attention wrote large intermediate matrices out to gpu memory and read them back. at long sequence lengths, moving those matrices took a big share of the run time.

flashattention reorganized the work into tiles that fit in the fast memory on the chip, and kept enough running state to combine the softmax across tiles, so the full attention matrix never went out to main memory. the result is the same exact attention, apart from floating point rounding. the paper reports a 3x training speedup on gpt-2 at sequence length 1k.

![the same attention run two ways. the standard way sends two n by n matrices out to main memory and back, flashattention keeps every tile on the chip and writes only the output. a sketch, not to scale](/assets/img/engineering-standard/flashattention.png)

what interests me is how easily a cost like that becomes part of what people believe about an algorithm. someone benchmarks an operation, finds it expensive, and the next person designs around that expense as if it came from the maths.

sometimes a measurement is telling you about the way the work was run, and very little about the work.

## how much time are you allowed to spend?

at 120 fps you have 8.33 ms per frame.

your allocator doesn't care that you have 8.33 ms. neither does the physics engine, the os scheduler, or the library that picks a bad moment for some expensive cleanup. if the deadline matters, somebody has to account for all of them.

![an 8.33 ms frame as a serial budget, and a new feature that needs more than the slack. made up numbers, and real pipelines overlap](/assets/img/engineering-standard/frame-budget.png)

take two implementations that each run a thousand operations. one takes 8 ms every time. the other takes 2 ms for 990 of them and 602 ms for the last ten.

their averages are identical.

if those operations are frames in a game, i have a strong preference.

![all 1,000 operations of both programs. both means are 8 ms, one never misses the deadline and the other freezes ten times](/assets/img/engineering-standard/same-mean.png)

![the bell curve meme, captioned for latency. meme template via imgflip](/assets/img/engineering-standard/meme-bell-curve.jpg)

distributed systems hit the same thing. if a request waits on 100 independent services and each is slow 1% of the time, about 63% of requests hit at least one slow one. independence is an assumption, and correlated delays change the number, but the arithmetic shows how a fine looking latency for each service adds up to a slow system. jeff dean and luiz barroso cover this in [the tail at scale](https://research.google/pubs/the-tail-at-scale/).

![the chance that a request waits on at least one slow server, as the number of servers grows](/assets/img/engineering-standard/tail-at-scale.png)

a budget is only useful when something enforces it. preallocating a fixed number of objects puts a bound on that pool's memory. it puts no bound on the time it takes to process those objects. for that you need to know how much work you admit, how it is synchronized and scheduled, and the hardware it runs on.

and there is a question that rarely shows up in architecture diagrams. what happens when the budget runs out?

can new work be refused? can it wait without an unbounded queue growing somewhere else? does the system lose data? does it stop taking requests? those answers are part of the design, and waiting for production traffic to supply them is an expensive way to decide.

![two buttons, captioned for a frame budget. meme template via imgflip](/assets/img/engineering-standard/meme-two-buttons.jpg)

## a very small benchmark

on 2 july 2019, a regular expression deployed to cloudflare's firewall exhausted the cpu across its network and caused a 27 minute outage. their [incident report](https://blog.cloudflare.com/details-of-the-cloudflare-outage-on-july-2-2019/) is worth reading in full.

the part that mattered ended in `.*(?:.*=.*)`. i rebuilt that shape on my laptop with python 3.13's `re` module. going from a 1,000 character line to a 32,000 character line took the match from about 0.33 ms to 329 ms. `[^=]*=.*` matches the same lines and took about 0.02 ms at 32,000 characters.

```python
import re, time

backtracking = re.compile(r".*(?:.*=.*)")
for n in (1000, 2000, 4000, 8000, 16000, 32000):
    line = "x" * n                      # no "=" anywhere, the worst case
    start = time.perf_counter()
    backtracking.match(line)
    print(n, "chars", round((time.perf_counter() - start) * 1000, 2), "ms")
```

![my measurement of the same regex shape, best of 5 runs at each length. every doubling of the line makes it four times slower](/assets/img/engineering-standard/regex.png)

the growth is what matters. absolute times change between machines and engines, but the bad pattern does more redundant backtracking every time the input grows, and its work rises with the square of the length.

a benchmark made only of short, ordinary inputs would have told you both versions were fine.

that is the part i care about for tests. a suite can be strong evidence that code works on one kind of input and almost no evidence about anything else.

my 120 tinygrad orders had exactly that limit. trying every arrangement of a small set of arguments sounds thorough, until you notice that the order was one dimension of the problem.

what you choose to vary usually matters more than how many cases you run.

## work that exists by accident

a naive collision pass checks every pair of objects. 16 objects means 120 pairs, and the work grows with the square of the count. if interactions are local, a grid only checks neighbours. the grid has its own cost, and a dense cluster can defeat it, but if the requirement never needed every pair, computing them was work that existed by accident.

![the same 16 entities, every pair against neighbours in a grid. the grid only helps if it covers space correctly, and a dense cluster can defeat it](/assets/img/engineering-standard/pairs.png)

the biggest example i know is the fast fourier transform. a plain fourier transform of n points takes about n² operations. around 1805, gauss found a way to split it recursively so it takes about n log n, used it to work out asteroid orbits, and never published it. james cooley and john tukey found it again in 1965, and for a million points it does about 50,000 times fewer operations.

![carl friedrich gauss, painted by christian albrecht jensen in 1840. public domain](/assets/img/engineering-standard/photo-gauss.jpg)

donald knuth's line about premature optimization is usually quoted halfway. the full sentence, from 1974, says to forget small efficiencies about 97% of the time, and not to pass up the opportunities in that critical 3%.

![expanding brain, captioned for optimization. meme template via imgflip](/assets/img/engineering-standard/meme-expanding-brain.jpg)

before you celebrate a faster component, check how much of the program it is. if 90% of a workload gets faster and the other 10% stays the same, the program can never get more than 10x faster. make that 90% sixteen times faster and the program gets about 6.4x faster.

![amdahl's law for four shares of the program. each curve flattens against its own ceiling, and the 90% curve never passes 10x. fixed work, no extra overhead](/assets/img/engineering-standard/amdahl.png)

the same arithmetic applies to your own time.

![xkcd 1205, is it worth the time, by randall munroe. cc by-nc 2.5, from xkcd.com/1205](/assets/img/engineering-standard/meme-xkcd-worth-the-time.png)

## what does passing a test establish?

hubble's main mirror was made with extraordinary precision, polished smooth to about 10 nanometres. it was also the wrong shape, because the instrument used to check it had one lens sitting 1.3 mm out of place.

![hubble's primary mirror being ground at perkin-elmer in 1979. nasa, public domain](/assets/img/engineering-standard/photo-hubble-mirror.jpg)

so the mirror was polished to match a wrong reference. two simpler instruments showed the error during manufacturing, and their results were dismissed because the main instrument was considered more accurate. [nasa's account of the flaw](https://science.nasa.gov/mission/hubble/observatory/design/optics/hubbles-mirror-flaw/) is worth reading, because the failure was never an inability to make something precise. the process produced exactly the shape its main check called correct.

the evidence used to establish correctness was itself wrong. the fix flew in december 1993.

![the core of galaxy m100 before and after the december 1993 servicing mission. nasa, public domain](/assets/img/engineering-standard/photo-hubble-m100.jpg)

i think of engineering judgment as three things, knowing what a system is for, knowing how it works, and having evidence that the two agree. hubble had the first two in abundance.

![purpose, mechanism and evidence. each side of the triangle is what you get when the opposite corner is missing. a model for this post, not an industry framework](/assets/img/engineering-standard/three-things.png)

software gives you plenty of chances to make a much cheaper version of the same mistake.

take a concurrent queue. you generate an implementation and ask an agent to write some tests. the tests push elements, pop them and check the values. everything passes.

did you show the queue is linearizable? did any test overlap a producer and a consumer? what happens when it fills up?

maybe none of that is required. if it is, the passing tests haven't shown you much about it.

a quiet system can fool you the same way. on 14 august 2003, the alarm software in firstenergy's control room in ohio stalled on a race condition and stayed stalled for over an hour, while transmission lines failed one after another. nobody in the room knew. the blackout that followed reached an estimated 55 million people. no alarms looked exactly like a quiet afternoon.

![the northeast at night from orbit, the evening before the blackout and the evening of it. noaa satellite imagery, public domain](/assets/img/engineering-standard/photo-blackout.jpg)

this is why i admire [how sqlite is tested](https://www.sqlite.org/testing.html). its developers build conditions that are inconvenient for the code on purpose. allocation failures, interrupted writes, damaged storage and failures in the middle of recovery all get tests. the database has to keep its promises while the world around it behaves badly.

the pentium division bug shows what happens when nobody checks the thing that is easy to check. intel's faster division unit used a lookup table with 2,048 cells, and five cells that should have held +2 never made it onto the chip. a table that size is small enough to check every entry against the maths it encodes. the recall in december 1994 ended in a $475 million pretax charge.

![an intel pentium of the generation with the division bug. public domain](/assets/img/engineering-standard/photo-pentium.jpg)

i'd love to see more software documentation say which properties the code was tested against, and under which conditions, instead of offering coverage as a general measure of confidence.

## the machine influences the mathematics

there is an interesting version of this happening in machine learning right now.

architectures get compared on mathematical properties, asymptotic complexity, parameter counts and state size. then somebody has to run them on real hardware and pay for the memory, the arithmetic and the communication.

the [mamba-2 algorithms and systems](https://pli.dais.princeton.edu/blog/2024/mamba-2-algorithms-and-systems) post describes how the first mamba's scan couldn't use tensor cores, the matrix units that do most of a modern gpu's arithmetic. mamba-2 reformulated the computation so most of it became matrix multiplication.

i find this relationship between hardware and architecture more interesting than the usual argument about whether transformers will be replaced. an architecture that becomes economically important attracts better kernels, specialized infrastructure, and eventually hardware built around its expensive operations. nvidia says blackwell ultra doubled the throughput of the units that compute softmax's exponentials. the next architecture has to compete with that entire ecosystem.

![a proposed loop between model design, kernels, silicon and serving cost. a hypothesis, not a proof](/assets/img/engineering-standard/feedback.png)

it's possible that two mathematically different approaches slowly take on similar computational shapes, because the same hardware and the same economics push on both. i don't know how far that goes. it seems worth studying, especially when an established architecture is compared with a new one whose execution strategy is still being worked out.

a benchmark between the two measures the architectures and the quality of their current implementations at the same time. separating those is hard, and i'd be careful drawing big conclusions from one comparison.

## writing software with agents

in 1946, giving eniac a new problem meant rewiring it by hand. today a coding agent writes a web service in minutes.

![two of eniac's programmers, betty jennings and frances bilas, setting it up for its demonstration in february 1946. us army, public domain](/assets/img/engineering-standard/photo-eniac.jpg)

i spend a lot of time working with coding agents, and what worries me most is how cheap it has become to pursue a wrong design. bad code was never the new part. programmers have produced plenty of it on their own for decades.

if i misunderstand a problem, i can now have an implementation, tests, documentation and benchmarks backing that misunderstanding by the end of an afternoon. the sheer amount of finished work makes the original premise feel more credible than it deserves.

there is a version of my tinygrad pr where i keep improving the code that reassembles the arguments, add more regression tests, and never ask why the arguments were split in the first place. an agent would have been very good at helping me build that version.

i could probably have made it look convincing, too.

![gru's plan, captioned for generated code. meme template via imgflip](/assets/img/engineering-standard/meme-gru.jpg)

that is why i care more and more about looking at the problem before generating anything. what information already exists? where does it live? who owns it? when does it change? which properties have to hold across those changes?

the answers often decide whether you need half the code you were about to write. agents can help investigate those questions too. i just want to check their answers before several thousand lines of implementation depend on them.

![spec, code and evidence are three separate jobs, and only the middle one got cheap](/assets/img/engineering-standard/spec-code-evidence.png)

richard feynman called the first principle of science not fooling yourself, since you are the easiest person to fool. at the challenger hearings in 1986 he dropped a piece of the shuttle's o-ring rubber into a glass of ice water to show it lost its spring in the cold. a big pile of convincing generated work makes fooling yourself easier than it has ever been.

![richard feynman in 1959. public domain](/assets/img/engineering-standard/photo-feynman.jpg)

when you hear one of these, ask for the thing on the right.

| you hear | ask for |
| --- | --- |
| it scales | how the resources grow with the load |
| it is fast | the workload, and the number |
| we need a framework | the requirement it meets |
| tests passed | which properties the tests checked |

![is this a pigeon, captioned for benchmarks. meme template via imgflip](/assets/img/engineering-standard/meme-pigeon.jpg)

## what i want to get better at

people who like systems programming tend to confuse engineering ability with being close to the hardware.

writing an allocator is technically interesting. writing your own renderer is technically interesting. neither makes the application better by itself.

if an existing library meets the requirements, including the resource limits, replacing it has to buy something beyond being an impressive exercise. understanding how that library works is still worth a lot, because it lets you notice when its assumptions stop fitting your problem.

that is the kind of knowledge i want to build.

for the projects i build, i want to be able to account for the memory they use, explain how their run time grows with the input, say which behaviour is guaranteed, and name the conditions where those guarantees stop holding.

i want my benchmarks to include cases where i expect my own implementation to lose. i want tests that would have caught the mistakes i actually made, and fewer that only reassure me about the parts i already understood.

and when somebody asks why an interface looks the way it does, i want a better answer than that everything else was already written around it.

none of this means every personal project needs the discipline of a spacecraft. how much verification is enough depends on what the software promises and what happens when it fails.

but i'd like to make fewer claims i can't back up.

if you tell me your program uses 3 mb of memory, i want to know what you counted. if it handles a million requests, i want to know what those requests look like. if you tell me it's correct, i want to understand the conditions under which it's correct.

these are also the questions i want people to ask about my own work, and i should be able to answer them without opening an ai chat.

## sources

- [pr #18649, buffers and args in any input order](https://github.com/tinygrad/tinygrad/pull/18649), tinygrad, with the full review.
- [punched card](https://en.wikipedia.org/wiki/Punched_card), the 1928 ibm card and the 80 column convention.
- [therac-25](https://en.wikipedia.org/wiki/Therac-25).
- [pipeline (unix)](https://en.wikipedia.org/wiki/Pipeline_(Unix)), and mcilroy's account of the night pipes went in.
- [hyatt regency walkway collapse](https://en.wikipedia.org/wiki/Hyatt_Regency_walkway_collapse).
- [knight capital group](https://en.wikipedia.org/wiki/Knight_Capital_Group), the 2012 trading loss.
- [hyrum's law](https://www.hyrumslaw.com/).
- [flashattention](https://arxiv.org/abs/2205.14135), dao et al., 2022.
- [nvidia-smi documentation](https://docs.nvidia.com/deploy/nvidia-smi/index.html).
- [the tail at scale](https://research.google/pubs/the-tail-at-scale/), dean and barroso, 2013.
- [details of the cloudflare outage on july 2, 2019](https://blog.cloudflare.com/details-of-the-cloudflare-outage-on-july-2-2019/).
- [the cooley tukey fft algorithm](https://en.wikipedia.org/wiki/Cooley%E2%80%93Tukey_FFT_algorithm), including gauss's version from around 1805.
- [structured programming with go to statements](https://doi.org/10.1145/356635.356640), knuth, 1974.
- [hubble's mirror flaw](https://science.nasa.gov/mission/hubble/observatory/design/optics/hubbles-mirror-flaw/), nasa.
- [northeast blackout of 2003](https://en.wikipedia.org/wiki/Northeast_blackout_of_2003).
- [how sqlite is tested](https://www.sqlite.org/testing.html).
- [pentium fdiv bug](https://en.wikipedia.org/wiki/Pentium_FDIV_bug).
- [mamba-2, algorithms and systems](https://pli.dais.princeton.edu/blog/2024/mamba-2-algorithms-and-systems), dao and gu, 2024.
- [making softmax more efficient with blackwell ultra](https://developer.nvidia.com/blog/making-softmax-more-efficient-with-nvidia-blackwell-ultra), nvidia.
- [eniac](https://en.wikipedia.org/wiki/ENIAC).
- [cargo cult science](https://calteches.library.caltech.edu/51/2/CargoCult.htm), feynman, 1974.
- xkcd comics [1172](https://xkcd.com/1172/), [1205](https://xkcd.com/1205/) and [2347](https://xkcd.com/2347/), by randall munroe, cc by-nc 2.5.
- [high agency in 30 minutes](https://www.highagency.com/), george mack, which got me to try this format.

every photo is public domain or cc0, from wikimedia commons, and the credits are in the captions. the memes use well known templates from imgflip with my captions, and the xkcd comics are used under their cc by-nc 2.5 licence with links back. i drew the diagrams, and the numbers in the made up scenarios are hypothetical.
