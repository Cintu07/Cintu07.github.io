---
title: building a hologram renderer in cuda
date: 2026-12-24
description: shero works out the shape of a small piece of glass, so that laser light going through it draws a different picture at every distance. how it works, how it fits on an 8 gb laptop card, and the bugs i hit on the way.
tags: cuda, gpu, holography, optics, fft
cover: /assets/img/shero/cover.jpg
---
shero is a program i wrote that works out the shape of a small square of glass. you shine a red laser through the glass and hold a screen behind it. at 40 mm the screen shows a rider on a horse, standing still. move it back 12 mm and the same horse is running, and every 12 mm after that it's a bit further into its stride, until you've gone through twelve pictures. nothing in the glass moves.

![horse. twelve pictures out of one piece of glass](/assets/film/horse.mp4)

before you get excited, nobody has made this glass. everything here is light worked out by a program, on my laptop. i'll get to what that leaves out.

the pictures are from 1878. a guy called eadweard muybridge lined up cameras along a race track in palo alto and photographed a mare galloping past them, and her name was sallie gardner. i picked his plate because it's already a sequence, so moving the screen plays it.

## what the glass does

the glass is 8.2 mm wide and clear all over. its surface is cut into 4096 by 4096 tiny squares, 2 micrometres each, and every square has its own height. the tallest one is about 1.4 micrometres higher than the lowest.

light is slower inside glass. behind a taller square the wave comes out a little late, and that's all the glass can do, make light late. it can't make any of it darker. people call that delay phase.

then the light from every square spreads out and runs into the light from all the others. where the waves arrive in step the screen is bright, and where they're out of step they cancel. if you move the screen, every wave has travelled a slightly different way to get there, so they add up to something else. that's why one piece of glass can hold more than one picture.

![the glass for the horses, with grey showing the delay. on the right, a patch 0.32 mm wide](/assets/img/shero/glass.jpg)

## finding sixteen million heights

you can't draw that pattern by hand, just look at it. shero starts from random heights, works out what the light does at all twelve distances, and compares that with the pictures i wanted. then it nudges every height a little in whatever direction makes the pictures less wrong. it does that 700 times, which takes two and a half minutes for the horses.

yeah, it's gradient descent, the same thing that trains a neural network, except there's no network. there's just light. it isn't my idea either, people at stanford's [computational imaging lab](https://www.computationalimaging.org/publications/neuralholography/) were making holograms this way years ago.

you can watch it happen. this one is a single picture, hokusai's great wave in negative, and while it forms every frame of the film is one step of the solve. it starts from random glass and you can read it after about a second. at the end i slide the screen away and it falls apart again.

![wave. random glass turning into a picture, one step per frame](/assets/film/wave.mp4)

to get light from the glass to the screen, the program splits the wave into millions of flat waves, each going in its own direction. flat waves are easy, because travelling only turns their phase by an amount you can write down. then it adds them all back up. the splitting and the adding are fast fourier transforms, ffts, and nearly all of the time goes into those.

one annoying thing about an fft is that it thinks the left edge of the picture touches the right edge. light that leaves on one side comes back in on the other. so the glass has to sit in the middle of an empty grid twice as wide, 8192 by 8192, and most of what i'm transforming is nothing.

between two pictures the light goes through a mess that nobody asked for. this is the screen on its way from the first horse to the second.

![the screen moving 12 mm, from the standing horse to the first running one](/assets/img/shero/slide.jpg)

## making it fit on the card

my laptop has an rtx 5060 with 8 gb, and the obvious way of doing this doesn't fit. something like pytorch would work out the wave at every distance and keep all of them, since it needs them again when it goes backwards to find the corrections. 64 pictures would need 8.7 gb, and that's on a grid half as wide as the one for the horses.

so shero does one distance at a time. it works out the wave, compares it, adds the correction to a running total, and uses the same memory again for the next one. the pictures wait in normal ram until they're needed. 4 pictures take 380 mb on the card and 64 pictures take 380 mb too.

it's also less work. every distance starts from the same split of the same light, so that part only happens once, and the corrections can be summed up before the last transform. the obvious way needs four transforms per picture and this one needs two.

## writing my own fft

nvidia's fft library, cufft, is really good. the problem is what happens around it. it reads the whole wave from memory, transforms it and writes it all back. then my code reads all of it again to do one tiny multiplication and writes it back, and then cufft reads it again. that's a lot of carrying for one multiplication.

so i wrote an fft where every gpu thread ends up holding the same positions it started with. then one program can finish a transform, compare the light with the picture and start the next transform, without putting the numbers down in between. each picture only takes two trips to the slow memory.

this is one step in milliseconds, on the smaller 4096 by 4096 grid. i wrote the three cufft versions too.

| pictures | cufft, plain | cufft, shared start and end | cufft, also skipping empty rows | shero |
|---|---|---|---|---|
| 1 | 20.8 | 19.1 | 15.3 | 4.2 |
| 4 | 78.3 | 52.3 | 42.8 | 14.8 |
| 16 | 305 | 184 | 153 | 58.3 |
| 64 | doesn't fit | 729 | 609 | 230 |

compare it with the third column, that's the fair one. shero is 3.6 times faster there for one picture and about 2.6 times faster for 16 or 64. i haven't raced it against anyone else's hologram code, so i don't know how it does there.

also, plug your laptop in before you benchmark anything. mine was at 7% battery once, which holds the gpu to 20 watts, and every number came out about four times worse.

## the solver cheated

the first good scores i got were fake. a camera sets its own exposure, so i let the program do that too, and it scored each picture after making it as bright as it needed to be. well, the solver worked out that a dark picture is the easiest one to get clean. it threw nearly all of the light outside the frame, where nothing was being checked, and drew a very nice picture with the bit it had left.

![a different piece of glass with my name in it, both shown at the same exposure](/assets/img/shero/dark.jpg)

the one on the left has the better score, 25.4 db against 22.2, and 10 db means ten times less error. it also uses a tenth of the light. now there's a limit on how far the exposure can go up, and if a picture is still too dark after that, it's just wrong.

## a number that was too big

light going 60 mm goes through about 115,000 waves on the way. only the last fraction of a wave matters, since that's what decides if two bits of light are in step. but a 32 bit number that has to hold 115,000 can only tell apart steps of about 0.008, and that error went into every picture.

most of that count is the same for every wave though, and a screen can't see a delay that everything shares. so i left it out. what remains is stored as two numbers, a big one and a small one that keeps what the big one had to round off. the error in the corrections went from 3 in 100,000 to under 2 in a million.

## the compiler ate a line

for a while some transform sizes gave garbage, and i was sure it was something i did with a lambda. nope. it came down to code shaped like this.

```cpp
int x = 1;
if constexpr (false)
    for (int i = 0; i < n; i++) x += 1;
x += 100;
```

on the gpu, `x += 100` never ran. nvidia's compiler, version 13.3 with microsoft's behind it, drops the line after the loop and doesn't say a word. my ten line test gave me 1 where it should've been 101. put curly braces around the loop and it works. so the braces stay, and there's a comment in the file telling the next person to leave them alone.

## how many pictures fit

every extra picture makes the others worse, because they all share the same light and the same heights. i solved the horses again with 400 steps each and took the average score.

| pictures in the glass | average score |
|---|---|
| 1 | 25.4 db |
| 2 | 25.6 db |
| 3 | 23.6 db |
| 6 | 19.3 db |
| 12 | 17.3 db |

even one picture isn't perfect, since the glass can only delay light and some grain is always left. two came out level with one. i only ran each row once and with different horses in it, so don't read anything into that 0.2.

at twelve you can still tell which legs are on the ground. the blobs around the hooves are bits of the other eleven.

## breaking it

every part of the glass sends some light to every part of the picture. so if you smash it, a piece should still show the whole picture, just rougher. this is a different piece of glass, with an eye at 130 mm.

![the same eye from the whole glass, about half of it, and four small pieces](/assets/img/shero/broken.jpg)

i did turn the brightness up for the broken ones, since less glass lets less light through. it doesn't work at every distance either. that glass also has a fingerprint at 40 mm, and the fingerprint lost its middle, because over such a short way the light has no room to spread.

## is any of this right

a wrong simulation draws nice pictures too, so looking at them proves nothing. `shero verify` works out the corrections a second time with slow 64 bit code that shares nothing with the fast one, and then checks that code by nudging the heights and seeing what changes. there's another script that takes the finished glass and redoes the light in numpy, straight from the textbook formula. for the horses the two agree on the brightness to about one part in a million. one of the distances it checks is between two pictures, where the solver never looked.

## the films

in the films a camera leaves the screen and flies around in the light. what you see on each screen is what the glass puts there. the rest is me. i hung a faint screen at every distance and put thin fog between them, because light going past you sideways is invisible, and the black floor is there because it looks good. in a real room you'd only see a picture where you held something up to catch it.

this one is a forest cut into eight sheets, 13 mm apart, and the camera goes down the middle.

![forest. eight sheets of trees, and i turned the rider up a bit so you can find them](/assets/film/forest.mp4)

there was supposed to be a full moon behind the trees. the solver refused. that light was worth more to it somewhere else, so it left the moon black and still gave itself 17 db for it, because most of that picture is black sky anyway. so yeah, that's another way the score lies.

then i put the moon behind ten shrine gates and it went black again.

part of it was me asking for something the glass can't do. it can only bend light by about 9 degrees, so a moon right behind a gate has to be lit through the middle of that gate, and i'd asked for the middle to be dark. now the moon is 40 mm behind the last gate, which is far enough for light to come in from above and below the picture. the other part was the score, so you can now tell shero that one picture counts more than the others.

![gates. ten pictures of a gate, 10 mm apart, and a moon made from nasa's maps](/assets/film/gates.mp4)

after that i made two more places the same way.

![cathedral. ten arches and a round window](/assets/film/cathedral.mp4)

![city. ten blocks of a street, and a tower 30 mm behind them](/assets/film/city.mp4)

if you look at the last one you can see it straining. there's a blur next to the person with the umbrella, and that's their light still passing through the picture behind them.

## what's not done

making it, mostly. cutting squares 2 micrometres wide to an exact height is a job for a chip factory. the program can stick to eight heights, which is easier to make and costs 2 to 3 db, and it can write out the height map, but i haven't talked to anyone who could cut it. real glass will be a bit wrong everywhere and idk yet how much of that the horses survive. it'd also be tiny. each horse is about 6 mm long.

there's a simpler version for a laser printer and clear film, with one picture at a time and squares about twenty times bigger. i haven't printed one yet, but it works in the simulation, even when i smudge the toner.

it only runs on windows with an nvidia card right now. the code is on [github](https://github.com/Cintu07/shero), and the films are there in 4k.
