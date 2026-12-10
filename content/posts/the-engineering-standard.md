---
title: the engineering standard
date: 2026-12-10
description: what are you actually willing to guarantee? judgment, machines and proof, worked through real engineering failures, one measurement on my laptop and some memes.
tags: engineering, performance, gpu, essay
cover: /assets/img/engineering-standard/photo-hubble-m100.jpg
---
> what are you actually willing to guarantee?

december 2026 / pavan

it's 2 in the morning and a storage service has stopped accepting writes. the dashboards disagree with each other, the last deployment looks innocent, and the person who wrote the code is asleep. you can call one engineer.

i'd call whoever finds out what is broken before changing anything, keeps what they saw apart from what they guessed, and tests an explanation before acting on it. how many languages they know, or how green their github graph is, tells me very little about any of that.

## when the alarm is the thing that broke

on the afternoon of 14 august 2003, overloaded transmission lines in ohio started failing one after another. the control room at firstenergy should have been full of alarms. a race condition in its energy management software, general electric's xa/21, had stalled the alarm system, and it stayed stalled for over an hour without anyone in the room knowing. the operators never got the warning that load needed moving. what should have been a local outage cascaded into a blackout that reached an estimated 55 million people across eight us states and ontario.

![the northeast at night from orbit, the evening before the blackout and the evening of it. noaa satellite imagery, public domain](/assets/img/engineering-standard/photo-blackout.jpg)

a monitoring system that has stopped looks the same as a quiet night. so at 2 am the first thing to check is the monitoring itself, when it last received data and when it last raised an alert.

## a perfect mirror in the wrong shape

hubble's main mirror is 2.4 m across, and perkin-elmer polished it smooth to about 10 nanometres. it is one of the most precisely made mirrors in history. when the telescope reached orbit in 1990, the first pictures came back blurred, because the mirror had been polished very precisely to the wrong shape. its outer edge was too flat by about 2,200 nanometres.

![hubble's primary mirror being ground at perkin-elmer in 1979. nasa, public domain](/assets/img/engineering-standard/photo-hubble-mirror.jpg)

the investigation traced it to the instrument used to check the shape during the final polishing. one lens inside it sat 1.3 mm out of place, so the mirror was ground until it matched a wrong reference. two simpler test instruments had shown the error during fabrication. those results were dismissed, because the main instrument was considered more accurate. the fix flew in december 1993, with corrective optics and a new camera that cancelled the error.

![the core of galaxy m100 before and after the december 1993 servicing mission. nasa, public domain](/assets/img/engineering-standard/photo-hubble-m100.jpg)

i'd split engineering judgment into three abilities, and hubble shows all of them. understanding the purpose of a system, understanding the mechanism that makes it work, and establishing evidence that the two agree. the purpose of the mirror was clear and the mechanism was superb. the evidence came from one instrument, and when other evidence disagreed with it, the disagreement was treated as noise.

![purpose, mechanism and evidence. each side of the triangle is what you get when the opposite corner is missing. a model for this post, not an industry framework](/assets/img/engineering-standard/three-things.png)

the three are skills, and you can practise them on a 100 line program as easily as on an inference server. when somebody asks whether your code is good, the useful answer starts with what it is supposed to do. a fast parser that accepts invalid input isn't automatically a good parser.

## which rules are real?

say you are asked to make a desktop app use less memory, and you're told the framework needs a certain number of processes. fair enough. but does the user need those processes, or does the framework?

constraints come from different places. physical limits come from the machine. required limits come from the actual problem and the people who depend on it. inherited limits come from earlier choices about software and interfaces. compatibility can be a real requirement, and sometimes it is only the name for an old decision.

![three kinds of constraint. they come from different places, so the answer to can you change it is different for each](/assets/img/engineering-standard/constraints.png)

grace hopper used to hand out pieces of wire about 30 cm long, 11.8 inches, the distance light travels in one nanosecond. when people asked why a signal to a satellite took so long, she would hold one up and point out how many of them fit between the ground and the satellite.

![grace hopper's nanoseconds, lengths of wire as long as light travels in a billionth of a second. smithsonian, public domain](/assets/img/engineering-standard/photo-hopper-nanosecond.jpg)

ibm's punched card from 1928 had 80 columns. the terminals that replaced cards showed 80 columns of text so old software kept working, and python's style guide still asks for lines under 79 characters. two digit years have the same history. writing 68 instead of 1968 saved space on cards and in memory when both were expensive, and the habit outlived the reason by decades, until the year 2000 made it a bug.

![an 80 column punched card, this one used by a french telephone exchange. cc0](/assets/img/engineering-standard/photo-punch-card.jpg)

inherited limits also arrive as dependencies. every library you build on brings its author's assumptions with it, and most of them are invisible until one of them fails.

![xkcd 2347, dependency, by randall munroe. cc by-nc 2.5, from xkcd.com/2347](/assets/img/engineering-standard/meme-xkcd-dependency.png)

before you work around a constraint for six months, find out where it came from. sometimes it is an old decision nobody has had a reason to revisit. and before you remove one, find out what it protects.

the therac-25 was a radiation therapy machine built from 1982 by atomic energy of canada. earlier machines used electromechanical locks to make sure a turntable inside was in the right position before the beam fired, and the therac-25 replaced those locks with software checks. the software had race conditions. an operator who edited the treatment settings quickly could leave the machine in a state the checks missed, and the screen showed only "malfunction 54". between 1985 and 1987 it gave at least six patients overdoses, some up to 250 times the normal dose, and some of them died.

## a lookup you never needed

imagine a multiplayer game. you click on another player and pick add friend. the server already knows which players are visible to your session, so why should the client send a name string for the server to resolve all over again?

the client could send an index into a mapping the session already has. the server turns slot 17 into an account id, checks that the mapping is still current, checks that you are allowed to do this, and updates the friendship.

![the same click as two contracts. the name version does four steps the slot version never needs. a sketch, not any real game's backend](/assets/img/engineering-standard/lookup.png)

the lookup itself is now constant work, though the whole transaction need not be. searching for a stranger by name is a different requirement, and it gets its own path. the important decision happened before anyone picked a hash table, when the interface decided whether the lookup was part of the problem at all. a lot of performance work is finding operations you can stop asking the machine to do.

a small interface can also make work disappear for everyone downstream. in 1973, in doug mcilroy's words "in one feverish night", ken thompson added pipes to unix. the next day people were chaining small programs into one-liners, because the contract between them was tiny, a stream of text in and a stream of text out, and any program that kept it could plug into any other.

## when an interface changes, the load moves

in the hyatt regency hotel in kansas city, two walkways hung one above the other from the ceiling. the original design ran one long rod through both, so each nut carried one walkway. during construction the steel fabricator proposed two shorter rods instead, with the lower walkway hanging from the upper one. that put the weight of both walkways on the nuts under the upper one. an engineer accepted the change on a phone call, without the calculation that would have shown the load had doubled. the original design was already weak, at 60% of what the building code required.

![the hanger detail as designed and as built. the change doubled the load on the nuts under the upper walkway. a simplified sketch, not to scale](/assets/img/engineering-standard/hyatt.png)

on 17 july 1981, during a dance in the lobby, both walkways fell. 114 people died and 216 were injured.

## every behaviour is part of the contract

hyrum wright, an engineer at google, wrote down what happens to an api once enough people use it. with a sufficient number of users of an api, it does not matter what you promise in the contract, all observable behaviors of your system will be depended on by somebody. timing, error message wording and the order of items in a list you never promised to sort all count.

![xkcd 1172, workflow, by randall munroe. cc by-nc 2.5, from xkcd.com/1172](/assets/img/engineering-standard/meme-xkcd-workflow.png)

## a flag that changed meaning

on 1 august 2012, knight capital put new trading code on its eight order routing servers for a new program at the new york stock exchange. a technician missed one of them. the new code reused a flag that used to switch on an old function called power peg, which the firm no longer used and which was still installed on that eighth server. orders carrying the flag reached it, power peg woke up, and the part of it that should have noticed when an order was filled no longer worked.

in about 45 minutes the system sent millions of orders, which turned into 4 million executions in 154 stocks, and knight took a $440 million loss. two contracts changed at once, the meaning of a flag and the set of servers that understood it, and nothing checked that all eight servers agreed before the market opened.

![panik kalm panik, captioned for a deploy. meme template via imgflip](/assets/img/engineering-standard/meme-panik.jpg)

## the array is not a religion

it is tempting to take the lookup example and decide that hash tables are bad and arrays are good. that is the same old mistake in a new form, picking an implementation before understanding the problem.

an array over a small, dense set of ids is excellent. a sparse key space, frequent ordered range queries or names typed in by users may call for something else. a balanced search tree gives logarithmic lookup in the worst case, and a hash table gives constant expected lookup under the right assumptions.

![the distracted boyfriend, captioned for data structures. meme template via imgflip](/assets/img/engineering-standard/meme-distracted.jpg)

ask what information the caller has, which operations the system supports and what the workload looks like. if those answers change, the right data structure can change too. thinking from first principles means you don't have to adopt somebody else's favourite data structure as a belief system.

## the machine moves bytes

a gpu advertises 100 tflop/s of arithmetic and 400 gb/s of memory bandwidth. give it a workload that does one floating point operation for every 4 bytes it reads.

at best, that workload reaches 100 gflop/s, because 400 billion bytes per second divided by 4 is 100 billion operations. that is 0.1% of the arithmetic the gpu advertises. nothing is wrong with the arithmetic units. the data doesn't arrive fast enough to keep them busy, and the peak only matters once the computation reuses each byte it loads many times.

![a roofline for the made up gpu. left of the ridge, memory bandwidth sets the speed, and the example workload sits a thousand times below the arithmetic it paid for](/assets/img/engineering-standard/roofline.png)

this is the idea behind the roofline model. count how many operations an algorithm does per byte it moves across the slowest memory it touches, and the total operation count starts to matter less.

the same gap runs all the way down the memory hierarchy. the numbers jeff dean and peter norvig popularized are old now and the exact values have moved, but the shape hasn't. here they are scaled so that an l1 cache hit takes one second.

![the classic latency numbers, scaled by two billion so an l1 cache hit takes one second. approximate values from about 2012](/assets/img/engineering-standard/latency.png)

`nvidia-smi` won't show any of this. its utilization number is the share of time any kernel was running. a kernel that waits on memory the whole time still counts as 100%.

![this is fine, captioned for gpus. meme template via imgflip](/assets/img/engineering-standard/meme-this-is-fine.jpg)

## the attention matrix was expensive

the transformer paper came out in 2017. the usual way to run attention computed the full matrix of scores between every pair of tokens, wrote it to gpu memory, read it back for the softmax, wrote the result, and read it again to multiply by the values. at long sequence lengths that matrix is enormous.

flashattention, in 2022, splits exact attention into tiles. it keeps a running record of the softmax normalization so the tiles can be combined, and the full matrix never goes to the gpu's main memory. the paper reports a 3x training speedup on gpt-2 at sequence length 1k, and 15% end to end on bert-large.

![the same attention run two ways. the standard way sends two n by n matrices out to main memory and back, flashattention keeps every tile on the chip and writes only the output. a sketch, not to scale](/assets/img/engineering-standard/flashattention.png)

the function is the same, apart from floating point rounding. what changed was the order of the work, so it moved far fewer bytes. keep that in mind when you judge an algorithm by its first implementation. how much of the cost belongs to the problem, and how much to the way somebody chose to run it?

## the frame has already started

at 120 frames per second, an application has 8.33 ms per frame. if the deadline is strict, every frame has to meet it, and rendering, simulation, synchronization and transfers all compete for the same machine.

so decide in advance what each subsystem may spend. bound the number of entities, reserve the memory, write down which work may be deferred, and define what happens when an operation can't be admitted. a fixed pool enforces a memory limit, and a promise to allocate less doesn't. time is harder, because bounded memory says nothing about scheduling, dependencies or the worst case latency of the hardware.

![an 8.33 ms frame as a serial budget, and a new feature that needs more than the slack. made up numbers, and real pipelines overlap](/assets/img/engineering-standard/frame-budget.png)

the budget is useful because it forces a decision. an expensive new feature means finding slack, trading something away or changing the requirement.

![two buttons, captioned for a frame budget. meme template via imgflip](/assets/img/engineering-standard/meme-two-buttons.jpg)

## same mean, different experience

two programs each run 1,000 operations. program a takes 8 ms every time. program b takes 2 ms for 990 of them and 602 ms for the other 10. both average exactly 8 ms.

if all you care about is total time, they are the same. if each operation is a frame, program b misses one percent of its 8.33 ms deadlines, and every miss is a 602 ms freeze.

![all 1,000 operations of both programs. both means are 8 ms, one never misses the deadline and the other freezes ten times](/assets/img/engineering-standard/same-mean.png)

it gets worse when requests fan out. if one request waits on 100 independent servers and each is slow one percent of the time, about 63% of requests are slow. jeff dean and luiz barroso worked through this case in the tail at scale. independence is a simplifying assumption, and correlated delays change the number.

![the chance that a request waits on at least one slow server, as the number of servers grows](/assets/img/engineering-standard/tail-at-scale.png)

![the bell curve meme, captioned for latency. meme template via imgflip](/assets/img/engineering-standard/meme-bell-curve.jpg)

## the worst case is also a case

on 2 july 2019, cloudflare deployed a new rule to its web application firewall. it exhausted the cpu on every core that handles http and https traffic across its network, and the service was down for 27 minutes. the rule contained one regular expression, and the part that mattered ended in `.*(?:.*=.*)`.

a backtracking regex engine, given a line with no equals sign in it, tries every way to split that line between the two `.*` before it gives up, so the work grows with the square of the length. i timed the same shape on my laptop with python 3.13's `re` module. a 1,000 character line takes 0.33 ms. a 32,000 character line takes 329 ms, between 327 ms and 331 ms over three fresh runs. `[^=]*=.*` matches exactly the same lines and takes 0.02 ms at 32,000 characters, because it never has two ways to split anything.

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

most requests never carry a 32,000 character line without an equals sign. a firewall runs its rules on all of them, including the strange ones.

## do less work before doing it faster

a naive collision pass over n entities checks every pair. many of those checks run in parallel easily, but the total work still grows with the square of n. if interactions are local, a spatial index shrinks the candidates. when each entity has at most c relevant neighbours, the candidate work drops to about c times n, plus the cost of building and maintaining the index.

![the same 16 entities, every pair against neighbours in a grid. the grid only helps if it covers space correctly, and a dense cluster can defeat it](/assets/img/engineering-standard/pairs.png)

none of that comes from using a gpu. dense regions can defeat a naive grid, and the index has its own cost. separate the work the requirement needs from the work that exists by accident. if the system really needs every pair, don't pretend you solved it by dropping pairs. if it doesn't, stop computing them.

the biggest example i know is the fast fourier transform. a plain discrete fourier transform of n points costs about n² operations. around 1805, gauss found a way to split it recursively so it costs about n log n, and used it to work out the orbits of two asteroids. he never published it in his lifetime. james cooley and john tukey found it again in 1965, and for a million points it does about 50,000 times fewer operations.

![carl friedrich gauss, painted by christian albrecht jensen in 1840. public domain](/assets/img/engineering-standard/photo-gauss.jpg)

donald knuth's line about premature optimization is usually quoted halfway. the full sentence, from 1974, says to forget about small efficiencies about 97% of the time, and not to pass up the opportunities in that critical 3%.

![expanding brain, captioned for optimization. meme template via imgflip](/assets/img/engineering-standard/meme-expanding-brain.jpg)

## a map instead of a theory

in august 1854, cholera broke out around broad street in soho, london, and 127 people on or near the street died in three days. by the end of the outbreak 420 had died. most doctors blamed miasma, bad air. john snow, a physician, talked to residents, recorded where the dead had lived and where they drew their water, and later drew the deaths on a map as small stacked bars. they clustered around the public water pump on broad street.

the parish authorities removed the pump's handle. snow himself wrote that the outbreak was probably already declining by then, because three quarters of the residents had fled within a week. he claimed what the map showed, that the pump was the source, and left the end of the outbreak unexplained.

![john snow's 1854 map of the broad street outbreak. each small black bar is one death. public domain](/assets/img/engineering-standard/photo-snow-map.jpg)

## the first bug had its evidence taped to the page

on 9 september 1947, the team running the harvard mark ii, grace hopper among them, traced a fault to relay 70 on panel f. a moth was stuck in it. they taped it into the logbook with the note "first actual case of bug being found".

![the harvard mark ii logbook, 9 september 1947, with the moth taped in. us naval history and heritage command, public domain](/assets/img/engineering-standard/photo-first-bug.jpg)

engineers had called faults bugs for decades before that, which is why the note is a joke. the page is still a good bug report. it has the time, the exact relay, and the cause physically attached.

## five missing entries

in 1994, thomas nicely, a mathematics professor at lynchburg college, found that his pentium gave slightly wrong answers to some divisions. intel's faster division unit used a lookup table, a programmable logic array with 2,048 cells, of which 1,066 should have held one of five values. when the design was turned into the mask for manufacturing, five cells that should have held +2 didn't make it onto the chip.

![an intel pentium of the generation with the division bug. public domain](/assets/img/engineering-standard/photo-pentium.jpg)

most people would never hit the error, and how much it mattered was argued about for weeks. in december 1994 intel recalled the chips, the first full recall of a computer chip, and its annual report listed a $475 million pretax charge. a table with 2,048 cells is small enough to check every entry against the math it encodes.

## a database that tests its own failures

the impressive part of sqlite is how it treats failure. a storage library is expected to stay correct when the world around it stops behaving.

as of version 3.42.0, the library was about 155.8 thousand lines of c, and the project had 590 times as much test code, about 92 million lines. one of its test suites reaches 100% branch coverage and 100% mc/dc coverage. its crash tests cut power in the middle of updates, and other tests inject i/o errors and failed memory allocations.

writing some data, reading it back and calling the database production ready is a different standard. the question is whether the implementation keeps its promised properties under the conditions it claims to support. none of this proves sqlite has no bugs. it shows what a serious attempt at reliability looks like.

## the last ten percent

amdahl's law is a warning for anyone optimizing a system. if 90% of a workload can be accelerated and the other 10% stays the same, the whole program can never get more than 10x faster, even if the first part takes no time at all. make that 90% sixteen times faster and the program gets about 6.4x faster.

![amdahl's law for four shares of the program. each curve flattens against its own ceiling, and the 90% curve never passes 10x. fixed work, no extra overhead](/assets/img/engineering-standard/amdahl.png)

a faster kernel isn't a proportionally faster application. profiling one component at a time eventually stops finding the next gain, which may come from removing a dependency, overlapping work, or changing the contract that requires the remaining work. when you celebrate a benchmark, look at the part of the system you didn't measure.

![left exit 12 off ramp, captioned for profiling. meme template via imgflip](/assets/img/engineering-standard/meme-exit-12.jpg)

the same arithmetic applies to your own time. before you spend a week making something faster, check how often it runs.

![xkcd 1205, is it worth the time, by randall munroe. cc by-nc 2.5, from xkcd.com/1205](/assets/img/engineering-standard/meme-xkcd-worth-the-time.png)

## people are part of the system

fred brooks wrote in 1975 that adding manpower to a late software project makes it later. new people need time to learn the system, the work has to be split before it can be shared, and everyone who must stay in sync is a channel. channels grow like the pairs in the collision example. 3 people have 3 of them, 5 have 10 and 8 have 28. brooks himself called the law an outrageous oversimplification.

![communication channels between people who all need to stay in sync](/assets/img/engineering-standard/channels.png)


## the model and the machine

llm architectures increasingly respond to the cost of inference. local attention, sparse attention and state compression all change how computation and memory get spent.

the influence runs both ways. mamba-2 restructured its computation to use tensor cores better. nvidia says blackwell ultra doubled the exponential throughput of its special function units to speed up softmax. the architectures that become common attract optimized kernels, allocators and scheduling, and they shape what hardware vendors accelerate. a new architecture competes against all of that.

![a proposed loop between model design, kernels, silicon and serving cost. a hypothesis, not a proof](/assets/img/engineering-standard/feedback.png)

i read this as a reason to study model design and execution design together, and to test whether a different execution strategy changes which architecture wins. it says nothing about whether transformers are worse.

## a bridge that moved from the first day

the tacoma narrows bridge opened on 1 july 1940. its deck was so slender that it moved up and down in the wind from the time it was built, and the construction crew called it galloping gertie. the state hired frederick farquharson, an engineering professor, to study the motion with wind tunnel models, and his first studies finished five days before the end.

on 7 november 1940, in winds of about 64 km/h, the deck began to twist and the twisting grew until the main span tore apart. the cause was aeroelastic flutter, where the wind feeds energy into the motion faster than the structure can damp it. the design accounted for the force of the wind on the deck. its aerodynamic behaviour was only studied once the bridge was already moving, and the studies were still going when it fell.

![the tacoma narrows bridge twisting on 7 november 1940, a frame from farquharson's film. public domain](/assets/img/engineering-standard/photo-tacoma.jpg)

richard feynman described the first principle of science in 1974 as not fooling yourself, since you are the easiest person to fool. twelve years later, at the hearings on the challenger disaster, he clamped a piece of the shuttle's o-ring rubber, dropped it into his glass of ice water, and showed it didn't spring back when cold. in his appendix to the report he wrote that for a successful technology, reality must take precedence over public relations, for nature cannot be fooled.

![richard feynman in 1959. public domain](/assets/img/engineering-standard/photo-feynman.jpg)

engineers fool themselves in a few repeat ways. the vague claim calls a system fast or reliable without naming a workload or a metric. the tool first decision picks a framework before anyone knows the requirements. an impressive implementation makes its author feel productive, so compare it with the simplest one that meets the same requirements. and the confirmation trap is a benchmark built around the conclusion you wanted. design a case where your favourite approach should lose, and if you can't imagine one, you probably don't understand the tradeoff yet.

when you hear one of these, ask for the thing on the right.

| you hear | ask for |
| --- | --- |
| it scales | how the resources grow with the load |
| it is fast | the workload, and the number |
| we need a framework | the requirement it meets |
| tests passed | which properties the tests checked |

![is this a pigeon, captioned for benchmarks. meme template via imgflip](/assets/img/engineering-standard/meme-pigeon.jpg)

## code got cheap, proof did not

in 1946, giving eniac a new problem meant rewiring it, plugging cables and setting switches by hand. it ran that way until 1948. today a coding agent can write a database interface, an allocator or a whole web service in minutes.

![two of eniac's programmers, betty jennings and frances bilas, setting it up for its demonstration in february 1946. us army, public domain](/assets/img/engineering-standard/photo-eniac.jpg)

writing an implementation and showing that it satisfies a contract are still two different jobs. if you ask for a concurrent queue, what does correct mean? fifo order, linearizability, bounded capacity, progress under contention? what happens on cancellation? a passing example may exercise none of the interesting cases.

nasa's systems engineering handbook separates verification, checking the thing against its requirements, from validation, checking it against the use it was meant for. you need both, because you can build a wrong specification perfectly. hubble's mirror passed its main test.

![spec, code and evidence are three separate jobs, and only the middle one got cheap](/assets/img/engineering-standard/spec-code-evidence.png)

as code gets cheaper to generate, stating a good problem, defining invariants and collecting evidence that could fail are worth more. the agent can help with those too, but what it produces is something to inspect, not a guarantee.

![gru's plan, captioned for generated code. meme template via imgflip](/assets/img/engineering-standard/meme-gru.jpg)

## write the contract first

pick a project you actually want to build. a small terminal renderer works well, with a 100,000 line scrollback, a fixed viewport and a memory limit you can measure.

describe the behaviour before choosing a data structure. state the memory limit and what it includes. does the scrollback live in ram or on disk? which terminal sequences are supported, and what happens to input that isn't? then build a small reference implementation, measure peak memory, update latency and output correctness, and run every candidate on the same representative workload and at least one adversarial but valid one.

| for every | write down |
| --- | --- |
| requirement | a property you can measure |
| resource limit | the mechanism that enforces it |
| failure mode | a test that triggers it |
| claim | an experiment that could prove it wrong |

![uno draw 25, captioned for generated code. meme template via imgflip](/assets/img/engineering-standard/meme-uno.jpg)

if your original idea loses, write that down too. the experiment is there to teach you something about the system, and justifying your first opinion isn't its job.

## how much margin is enough

john roebling designed the brooklyn bridge's cables to be six to eight times stronger than they needed to be. during construction, a contractor supplied wire that had failed its tests, and by the time anyone found out, it was already spun into the cables, so it was left in place. washington roebling, who ran the work after his father's death, worked out that the bridge would still be four times as strong as necessary, and added 150 extra wires to each cable. it opened in 1883 and still carries traffic.

![the brooklyn bridge's cables being spun in 1878. public domain](/assets/img/engineering-standard/photo-brooklyn.jpg)

not every program needs a margin like that, a formal proof, a custom allocator or a performance model. a personal script and a storage engine have very different consequences when they fail. the standard should match the size of the claim and the cost of being wrong. if you promise a resource bound, show what enforces it. if you promise correctness, state the properties and the assumptions. if you promise a speedup, give the baseline and the conditions.

when a system looks needlessly expensive, build a small version of the problem, measure an alternative against it, and publish the numbers, including the runs where the alternative lost.

## sources

- [hubble space telescope](https://en.wikipedia.org/wiki/Hubble_Space_Telescope), the mirror flaw and the allen commission.
- [punched card](https://en.wikipedia.org/wiki/Punched_card), the 1928 ibm card and the 80 column convention.
- [hyatt regency walkway collapse](https://en.wikipedia.org/wiki/Hyatt_Regency_walkway_collapse).
- [flashattention](https://arxiv.org/abs/2205.14135), dao et al., 2022.
- [the tail at scale](https://research.google/pubs/the-tail-at-scale/), dean and barroso, 2013.
- [the cooley tukey fft algorithm](https://en.wikipedia.org/wiki/Cooley%E2%80%93Tukey_FFT_algorithm), including gauss's version from around 1805.
- [structured programming with go to statements](https://doi.org/10.1145/356635.356640), knuth, 1974.
- [how sqlite is tested](https://www.sqlite.org/testing.html).
- [mamba-2, algorithms and systems](https://pli.dais.princeton.edu/blog/2024/mamba-2-algorithms-and-systems), princeton, 2024.
- [making softmax more efficient with blackwell ultra](https://developer.nvidia.com/blog/making-softmax-more-efficient-with-nvidia-blackwell-ultra), nvidia.
- [tacoma narrows bridge (1940)](https://en.wikipedia.org/wiki/Tacoma_Narrows_Bridge_(1940)).
- [cargo cult science](https://calteches.library.caltech.edu/51/2/CargoCult.htm), feynman, 1974.
- [eniac](https://en.wikipedia.org/wiki/ENIAC).
- [fundamentals of systems engineering](https://www.nasa.gov/reference/2-0-fundamentals-of-systems-engineering/), nasa.
- [brooklyn bridge](https://en.wikipedia.org/wiki/Brooklyn_Bridge), the wire fraud and the extra wires.
- [nvidia-smi documentation](https://docs.nvidia.com/deploy/nvidia-smi/index.html).
- [northeast blackout of 2003](https://en.wikipedia.org/wiki/Northeast_blackout_of_2003).
- [therac-25](https://en.wikipedia.org/wiki/Therac-25).
- [pipeline (unix)](https://en.wikipedia.org/wiki/Pipeline_(Unix)), and mcilroy's account of the night pipes went in.
- [hyrum's law](https://www.hyrumslaw.com/).
- [knight capital group](https://en.wikipedia.org/wiki/Knight_Capital_Group), the 2012 trading loss.
- [latency numbers every programmer should know](https://gist.github.com/jboner/2841832).
- [details of the cloudflare outage on july 2, 2019](https://blog.cloudflare.com/details-of-the-cloudflare-outage-on-july-2-2019/).
- [brooks's law](https://en.wikipedia.org/wiki/Brooks%27s_law).
- [1854 broad street cholera outbreak](https://en.wikipedia.org/wiki/1854_Broad_Street_cholera_outbreak).
- [pentium fdiv bug](https://en.wikipedia.org/wiki/Pentium_FDIV_bug).
- xkcd comics [1172](https://xkcd.com/1172/), [1205](https://xkcd.com/1205/) and [2347](https://xkcd.com/2347/), by randall munroe, cc by-nc 2.5.
- [high agency in 30 minutes](https://www.highagency.com/), george mack, which got me to try this format.

every photo is public domain or cc0, from wikimedia commons, and the credits are in the captions. the memes use well known templates from imgflip with my captions, and the xkcd comics are used under their cc by-nc 2.5 licence with links back. i drew the diagrams, and the numbers in the made up scenarios are hypothetical.
