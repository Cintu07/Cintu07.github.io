---
title: modern software is bloated, and the cost lands on someone else's computer
date: 2026-11-24
description: a browser tab holding hundreds of megabytes isn't worth mentioning anymore. on bloat, browsers, cheap hardware that belongs to somebody else, and ai that won't stay out of the way.
tags: software, performance, browsers, essay
---
november 2026 / pawan

something about modern computing has been bothering me for a while. we have remarkably fast processors, storage that would have seemed absurd twenty years ago, powerful gpus and decades of operating system engineering behind us. yet opening a browser, a code editor and a handful of everyday applications can still make a reasonably capable computer struggle. somewhere along the way, this became an unremarkable part of using a computer.

i find it particularly interesting how our perception of what constitutes reasonable resource consumption has changed. a browser tab occupying several hundred megabytes of memory is hardly worth mentioning anymore. a text editor using a gigabyte or two doesn't surprise anyone. we've become quite comfortable shipping entire browser engines alongside desktop applications, sometimes for functionality that isn't particularly complicated. individually, most of these decisions have reasonable explanations. collectively, i'm not sure we've given enough thought to where they've taken us.

## the rather expensive business of displaying information

consider something as ordinary as scrolling through x. from a user's perspective, it's mostly a collection of text, images and a few interactive elements. from the computer's perspective, it's a considerably more involved affair. there's a javascript runtime, a dom tree, style and layout calculations, decoded image buffers, application state, network activity, caches and all the infrastructure that keeps a modern browser running.

none of these things are inherently wasteful. the browser needs to provide a reasonably secure and consistent environment in which arbitrary applications can execute. that's an extraordinarily difficult problem. what interests me is the disparity between the information we're consuming and the resources required to consume it.

the actual text in fifty posts might amount to a few kilobytes. naturally, rendering and interacting with those posts requires more than simply storing their text, but the difference between the two is worth examining. the same applies to reading an article, checking messages or browsing a list of products. these aren't especially demanding computational problems, yet the software we've built around them often is.

i'm not suggesting that every application should be a collection of static html documents. i do, however, think we've become rather generous in our definition of necessary overhead.

## perhaps the browser doesn't need to do everything

i have enormous respect for the people working on chromium, firefox and webkit. a modern browser is effectively an application platform in its own right. it deals with untrusted code, process isolation, networking, graphics, accessibility and an almost unreasonable amount of backwards compatibility. considering what we ask of browsers, it's remarkable that they work as well as they do.

what i'm less convinced about is our decision to make the browser the default environment for practically every kind of software. there's an interesting distinction between a program designed to execute arbitrary websites and one designed to consume information from a particular service. the former has to accommodate an enormous range of possibilities. the latter knows quite a lot about the data it expects and how that data will be presented.

a purpose-built client for a service like x or reddit could, in principle, operate quite differently from its website. it could retrieve structured data through an api, maintain a bounded local cache and render content using a much smaller set of components. whether that's commercially feasible is another matter entirely. api access, authentication, feature parity and the willingness of companies to support third-party clients are substantial obstacles. but the architectural distinction is interesting nonetheless.

there's also plenty of work worth doing within browsers themselves. freezing an inactive tab reduces its execution overhead but may leave much of its memory allocated. discarding it can reclaim substantially more memory, at the expense of losing its live execution state. i'd be interested in seeing more experimentation with the space between those approaches, particularly around what application state actually needs to survive and how cheaply it can be reconstructed.

image handling is another interesting example. an ordinary 4000 × 3000 photograph, decoded into an uncompressed four-byte-per-pixel representation, occupies roughly 48 mb. if the image is being displayed at a fraction of its original dimensions, retaining that entire representation may be unnecessary. browsers and image libraries already employ various optimisations here, but it illustrates a broader point: the representation most convenient for the software isn't necessarily the representation most appropriate for the task.

there's no single clever optimisation that will fix browser memory consumption. it's more likely to come from hundreds of relatively uninteresting decisions about allocation, caching, rendering and the lifetime of resources. unfortunately, those are precisely the sorts of improvements that don't make particularly exciting product announcements.

## hardware is cheap, depending on who you ask

there's an old argument in software engineering that developer time is expensive and hardware is cheap. in certain circumstances, particularly when a company owns the infrastructure and can calculate the cost of an optimisation against the cost of additional hardware, this is perfectly sensible advice.

it becomes a rather different proposition when the hardware belongs to somebody else.

an additional gigabyte of memory consumption is barely noticeable on a developer's workstation with 64 gb of ram. on a laptop with 8 gb, particularly one running several applications simultaneously, it can mean considerably more paging, longer interruptions and a generally unpleasant experience. neither machine is doing anything fundamentally different from the user's perspective. one simply has more resources available to absorb the overhead.

i think this is an aspect of software efficiency that deserves considerably more attention. hardware isn't equally affordable everywhere. there are students, small businesses and ordinary working people trying to get another three or four years out of machines that are still perfectly functional. their requirements haven't necessarily changed all that much. they still need to browse the internet, write documents, communicate with people and perhaps do a bit of programming. nevertheless, the amount of hardware required to do these things comfortably keeps changing.

it's easy for us, as developers, to forget about this when our development environments bear little resemblance to the machines our software eventually runs on. if an application feels responsive on the computer it was developed on, there's a natural tendency to consider its performance acceptable.

the cost of that assumption doesn't disappear. it shows up on somebody else's computer, and eventually, in the price of their next one.

## the ai problem

the current enthusiasm for putting ai into software makes this discussion particularly relevant. i find much of the technology genuinely fascinating, and there are applications of it that i wouldn't particularly want to give up. what i'm less enthusiastic about is the apparent assumption that every existing piece of software needs to become an ai product.

there's a considerable difference between building a feature because it solves a problem and building one because the market currently expects it to exist. the latter seems to account for a fair amount of what's being shipped at the moment.

not every ai integration is computationally expensive on the user's machine. many simply communicate with a remote service. but even then, there are additional systems to maintain, dependencies to manage and resources being consumed somewhere. local inference introduces another set of considerations altogether, particularly around memory, storage and power consumption.

what bothers me isn't the existence of these features. it's the tendency to make them part of an application's ordinary operation regardless of whether the person using it has any interest in them. if i open a text editor to change a configuration file, i'd quite like the cost of that operation to remain approximately the cost of editing a text file.

we've also become surprisingly good at making complicated software look simple. a beautifully designed interface can conceal an enormous amount of infrastructure underneath it. this is often desirable from a usability standpoint, but it makes unnecessary complexity much less apparent, even to the people responsible for building the product.

i suspect some of the more interesting engineering work in ai over the next few years will involve making these capabilities cheaper to run, more selective about when they run and considerably less intrusive. i'd much rather have a useful feature that knows when to stay out of the way than an impressive one that insists on being present everywhere.

## what happened to writing lightweight software?

niklaus wirth was writing about the growing resource requirements of software in a plea for lean software back in 1995. what's slightly depressing about reading it now is how familiar much of the discussion feels. we've had several decades of extraordinary hardware improvements since then, and we're still having essentially the same conversation.

i don't think the answer is to romanticise older software. modern applications do things that their predecessors couldn't, and many of the abstractions we rely on exist for good reasons. frameworks allow small teams to build and maintain sophisticated products. garbage collection eliminates entire categories of programming errors. process isolation makes browsers safer. accessibility, internationalisation and security all introduce complexity that is well worth having.

nor do i think a program written in c is automatically better than one written in javascript. i've seen enough of software development to appreciate that making something maintainable, reliable and reasonably easy to change is a difficult engineering problem in itself.

what i'd like to see is a little more consideration given to the runtime cost of our decisions. when we introduce a dependency, we generally think about how much development time it saves and whether it's maintained. do we give comparable attention to what it allocates, what it initialises and whether we actually need most of its functionality? when designing an application, how often do we establish a memory budget alongside our other requirements? how often do we measure what happens after the application has been running for an entire working day rather than just the first thirty seconds?

these are fairly mundane engineering questions, but i think answering them consistently would make a noticeable difference to the software people use every day.

there's also something to be said for knowing when to stop optimising. spending a week reducing an application's memory consumption by a few kilobytes is probably a poor use of someone's time. building an unusable application merely to boast about its small executable size is equally pointless. efficiency needs to be considered in relation to the work being done, the people doing it and the machines available to them.

the point is to avoid unnecessary work, not useful work.

## a final thought

i sometimes wonder what everyday computing would feel like if we had spent a little more of the hardware improvements of the last twenty years on responsiveness rather than accommodating additional layers of software.

imagine being able to leave applications open without periodically checking which one is consuming all your memory. or keeping a laptop for seven or eight years because the software you use hasn't gradually outgrown it. neither seems like a particularly unreasonable expectation given how capable computers have become.

i'd like to see resource efficiency become something we take pride in again. not as an exercise in nostalgia, or as an argument against modern frameworks, but as an ordinary part of building good software. there's a great deal of satisfaction in making a complicated task inexpensive to perform, particularly when doing so requires a better understanding of the problem rather than simply more powerful hardware.

we're quite good at celebrating what new software can do. perhaps we ought to spend a little more time considering what it costs to do it.

first posted [on x](https://x.com/pawankalyandev/status/2125237640152928426). it's also why [tinyphi](https://tinyphi.vercel.app) exists.
