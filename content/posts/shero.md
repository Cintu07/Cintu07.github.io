---
title: shero, twelve photographs of a horse in one piece of glass
date: 2026-12-24
description: a program that works out the shape of a small piece of glass, so that laser light passing through it draws a different picture at every distance. how it works, how it fits on an 8 gb card, and the bugs that cost me the most.
tags: cuda, gpu, holography, optics, fft
cover: /assets/img/shero/cover.jpg
---
shero is a program i wrote that works out the shape of a small square of glass. you shine a red laser through the glass and hold a screen behind it. at 40 mm the screen shows a rider on a horse, standing still. at 52 mm the same horse is running, and every 12 mm after that it's a bit further into its stride. there are twelve pictures in there and nothing in the glass moves.

the pictures are from 1878. eadweard muybridge lined up cameras along a race track in palo alto and photographed a mare called sallie gardner galloping past them. i picked his plate because it's already a sequence, so moving the screen plays it.

nobody has made this glass. everything on this page is light worked out by a program, and near the end i go through what that leaves out.

![the running pictures, one for every 12 mm the screen moves](/assets/img/shero/gallop.webp)

## what the glass does

the glass is 8.2 mm wide and clear all over. its surface is cut into 4096 by 4096 tiny squares, each 2 micrometres across, and each square has its own height. the tallest is about 1.4 micrometres higher than the lowest.

light is slower inside glass, so behind a taller square the wave comes out a little late. that delay is called phase, and it's the only thing the glass can change. it can't make any part of the light darker.

after the glass, the light from every square spreads out and overlaps with the light from the others. where the waves arrive in step the screen is bright, and where they arrive out of step they cancel. if you move the screen, every wave has travelled a slightly different way to get there, so they add up differently. that's how one piece of glass can hold more than one picture.

![the glass for the horses, with grey showing the delay. on the right, a patch 0.32 mm wide](/assets/img/shero/glass.jpg)

## finding sixteen million heights

you can't draw that pattern by hand. shero starts from random heights, works out what the light does at all twelve distances, and compares each result with the picture that should be there. then it moves every height a little in the direction that makes the pictures less wrong, and does it again 700 times. for the horses that takes two and a half minutes on my laptop.

it's the same gradient descent that trains a neural network, with the physics of light sitting where the network would be. the idea isn't mine. people at stanford's [computational imaging lab](https://www.computationalimaging.org/publications/neuralholography/) were making holograms this way years ago.

![a photograph from the plate, the shape i cut out of it, and what the light draws at 124 mm](/assets/img/shero/steps.jpg)

to move light from the glass to a screen, the program splits the wave into millions of flat waves, each going in its own direction. a flat wave is easy, because travelling only turns its phase by an amount you can write down. then it adds them all back together. the splitting and the adding are both fast fourier transforms, ffts, and nearly all of the running time goes into them.

the transform treats the picture as if its left edge touched its right edge, so light leaving one side would come back in on the other. to stop that, the glass sits in the middle of an empty grid twice as wide, 8192 by 8192.

between two pictures the light goes through a mess that nobody asked for. this is what the screen shows on the way from the first horse to the second:

![the screen moving 12 mm, from the standing horse to the first running one](/assets/img/shero/slide.jpg)

## making it fit on the card

my laptop has an rtx 5060 with 8 gb of memory, and the plain way of doing this doesn't fit in it. the plain way is what a library like pytorch would do. it works out the wave at every distance and keeps all of them, because it needs them again when it goes backwards to find the corrections. for 64 pictures that's 8.7 gb, and that's on a grid half as wide as the one for the horses.

shero does one distance at a time. it works out the wave, compares it, adds the correction to a running total and reuses the same memory for the next one. the pictures stay in the laptop's normal memory and get copied over just before they're needed. so 4 pictures take 380 mb on the card, and 64 pictures also take 380 mb.

doing it this way saves work too. every distance starts from the same split of the same light, so that only has to happen once, and the corrections can be added up before the last transform. the plain way needs four transforms for each picture and this needs two.

## writing my own fft

nvidia has a very good fft library, called cufft. my problem was with what happens between its calls. it reads the whole wave from memory, transforms it and writes it all back. then my code reads all of it again to do one small multiplication, writes it back, and cufft reads it again.

so i wrote an fft where every thread on the gpu finishes holding the same positions it started with. that means one program can finish one transform, compare the light with the picture and start the next transform, while the numbers stay in the gpu's small fast memory. each picture costs two trips to the big slow memory.

this is the time for one step, in milliseconds, on that smaller 4096 by 4096 grid. the first three columns are versions i wrote with cufft.

| pictures | cufft, plain | cufft, shared start and end | cufft, also skipping empty rows | shero |
|---|---|---|---|---|
| 1 | 20.8 | 19.1 | 15.3 | 4.2 |
| 4 | 78.3 | 52.3 | 42.8 | 14.8 |
| 16 | 305 | 184 | 153 | 58.3 |
| 64 | doesn't fit | 729 | 609 | 230 |

the third column is the fair one to compare with. shero is 3.6 times faster than that for one picture and about 2.6 times faster for 16 or 64. i haven't raced it against anyone else's hologram code.

if you run the benchmark yourself, plug the laptop in. mine was at 7% battery once, which holds the gpu to 20 watts, and every number came out about four times worse.

## the solver cheated

the first good scores i got were fake. a camera sets its exposure, so i let the program do that too, and scored each picture after making it as bright as it needed to be. the solver worked out that the easiest clean picture is a dark one. it threw nearly all of the light outside the frame, where nothing was being checked, and drew a very clean picture with the little it had left.

![a different piece of glass with my name in it, both shown at the same exposure](/assets/img/shero/dark.jpg)

the left one has the better score. it's 25.4 db against 22.2, where 10 db means ten times less error. it also uses a tenth of the light. now there's a limit on how far the exposure can go up, and a picture that's too dark just counts as wrong. every other score in this post has that limit on.

## a number that was too big

light going 60 mm goes through about 115,000 waves on the way. only the last fraction of a wave decides whether two bits of light are in step, but a 32 bit number that has to hold 115,000 can only tell apart steps of about 0.008. that error went into every picture.

most of that count is the same for every wave, and a screen can't see a delay that everything shares, so i left it out. what remains gets stored as two numbers, a big one and a small one that holds what the big one had to round off. the error in the corrections went from 3 in 100,000 to under 2 in a million.

## the compiler ate a line

for a while some transform sizes gave garbage. i was sure it was something i did with a lambda, and i was wrong. it came down to code shaped like this:

```cpp
int x = 1;
if constexpr (false)
    for (int i = 0; i < n; i++) x += 1;
x += 100;
```

in gpu code, the `x += 100` never ran. nvidia's compiler, version 13.3 with microsoft's one behind it, drops the line after the loop and says nothing. a ten line test gave me 1 where it should have been 101. with curly braces around the loop it works, so the braces stay, with a comment in the file saying why.

## how many pictures fit

every extra picture makes the others worse, because they all share the same light and the same heights. i solved the horses again with 400 steps each, and took the average score:

| pictures in the glass | average score |
|---|---|
| 1 | 25.4 db |
| 2 | 25.6 db |
| 3 | 23.6 db |
| 6 | 19.3 db |
| 12 | 17.3 db |

one picture isn't perfect either, since the glass can only delay light and some grain is always left. two came out level with one. i only solved each row once, with different horses in it, so don't read anything into that 0.2.

at twelve you can still tell which legs are on the ground. the blobs around the hooves are pieces of the other eleven.

## breaking it

every part of the glass sends some light to every part of the picture. so if you break it, a piece should still show the whole picture, only rougher. this is a different piece of glass with an eye at 130 mm.

![the same eye from the whole glass, about half of it, and four small pieces](/assets/img/shero/broken.jpg)

i turned the brightness up for the broken ones, since less glass lets through less light. it also depends on the distance. the same glass has a fingerprint at 40 mm, and that one lost its middle, because over such a short way the light doesn't have room to spread.

## checking it

a wrong simulation also draws nice pictures, so looking at them proves nothing. `shero verify` works out the corrections a second time with slow 64 bit code that shares nothing with the fast version, and checks that code by actually nudging the heights and seeing what changes. another script takes the finished glass and redoes the light in numpy from the textbook formula. for the horses the two agree on the brightness to about one part in a million, and one of the distances it checks is between two pictures, where the solver never looked.

## what's staged in the film

[the film](https://github.com/Cintu07/shero/releases/tag/v0.1.0) starts on the screen and then the camera swings out to the side, and you see all twelve horses standing in the light at once.

![a frame from the film](/assets/img/shero/cover.jpg)

the light on every horse is what the glass puts there. the rest is me. i hung a faint screen at every distance and put thin fog between them, because light going past you sideways is invisible. the black floor and the film grain are there because they look good. in a real room you'd see a horse only where you held something up to catch it.

## what's not done

the big one is making it. cutting squares 2 micrometres wide to an exact height is the kind of job a chip factory does. the program can limit itself to eight heights, which is easier to make and costs 2 to 3 db, and it can write out the height map, but i haven't talked to anyone who could cut it. real glass will also be a bit wrong everywhere, and i don't know yet how much of that the horses survive. and it's small. each horse would be about 6 mm long.

there's also a simpler version for a laser printer and clear film, with one picture at a time and squares about twenty times bigger. i haven't printed one yet, so all i know is that it works in the simulation, even with smudged toner.

it only runs on windows with an nvidia card right now. the code is on [github](https://github.com/Cintu07/shero).
