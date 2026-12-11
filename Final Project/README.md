# The Last Transmission

*A tabletop escape room by Jonathan Tumalle · Solo project*

You intercept a radio call. Someone has leaked the names of undercover agents, and the team is walking into a trap. Can you get a warning through to Director Ellis in eight minutes?

[Project plan](#project-plan) · [How to play](#how-to-play) · [Design process](#design-process) · [User testing](#user-testing) · [Build archive](#build-archive) · [Reflection](#reflection)

**[▶ Watch the final design demo](https://drive.google.com/file/d/1dFHQRno1gXSgQ99kRq1heseiZWXjcY4A/view?usp=share_link)** · **[▶ Classroom playtest videos](#user-testing)**

[<img src="media/tabletop.jpg" width="440" alt="Watch the final design demo. The operator reference and radio console sit above three wooden controls.">](https://drive.google.com/file/d/1dFHQRno1gXSgQ99kRq1heseiZWXjcY4A/view?usp=share_link)

*The presentation setup. From left to right, the decoder wheel, receiver and transmitter.*

## Project plan

### Initial exploration notes

I came up with the idea for an escape room in a briefcase on my own, before I brought it to Codex. Here is my [original concept submission](submitted-plan.md#original-submitted-concept) in full.

> **Escape room in a briefcase**
>
> Users are given the task to decode a secret message by solving a series of connected puzzles. The puzzles require user interactions of different components of the box like an encoder or joystick

[<img src="media/briefcase-sketch.jpg" width="520" alt="Hand-drawn briefcase with a selector, display and patch panel. Arrows below show how a player acts, receives feedback and chooses the next move.">](media/briefcase-sketch.jpg)

*My sketch of the briefcase and the interaction between the player and the box.*

The question at the bottom of my sketch was how a player would know what to try next. On the receiver, for example, moving the joystick changes the wave immediately. Players can see whether they're getting closer before they solve anything.

### Developing the idea

Later, I used Codex to brainstorm other directions, including a storytelling photo box and a physical controller for AI workflows. I stuck with the escape room because I could design the puzzles, build the controls and write the software that connects them.

My [submitted project plan](submitted-plan.md#submitted-project-plan) used locks and sensors to detect when compartments opened. For the presentation, I built three tabletop panels and let the Pi reveal clues on screen. That left me with a design question. **How could the game tell players enough to keep going while leaving them the fun of figuring it out?**

| When | How the build progressed |
| --- | --- |
| Nov 16–18 | Storyboard the mission, print the puzzles and prototype the receiver. |
| Nov 28–29 | Document the early tests, check cable detection and connect the three puzzles on the Pi. |
| Dec 5–6 | Design mounts, add the 7-inch console and save wheel calibration between games. |
| Dec 7–10 | Present the game, then revise instructions, timing and reset behavior for an unattended exhibit. |

**Parts.** Raspberry Pi 5, GPIO splitter, small receiver display with two buttons, 7-inch HDMI display, Qwiic joystick and green button, push encoder with a decoder disk, USB speaker, eight banana sockets, eight 1 kΩ resistors and four patch cables. A microphone is optional.

**Fallbacks.** My original backup was a removable panel and envelopes or combination locks for the reveals. Once the clues moved on screen, I planned [substitutes for the wheel and cable scanner](design-document.md#fallback-preserving-three-puzzles). The current game can run on the small display alone and accepts button reports without a microphone.

## How to play

These instructions cover the updated exhibit version. The [classroom videos](#user-testing) show the earlier version. The [two-player test](#two-player-test) shows the game with the countdown.

1. **Tune.** Press green to start. Move the joystick left or right to match the wave spacing on the small screen. Each match recovers a diagnostic record.
2. **Decode.** Turn the wheel until the numbers beside Triangle and Moon satisfy both records. Press the dial to reveal two dispatches.
3. **Patch.** Use the wheel and handout to translate the symbols into requirements. Match each source to a different port, connect the cables and press green. The Pi checks the actual connections and lets you retry.
4. **Report.** Tell Ellis whether to cancel or proceed using the microphone or receiver buttons. The radio announces the outcome.

## Design process

### What should each puzzle reveal?

The [Tesla Box](https://puzzlepotato.com/products/tesla-box) inspired the wooden mechanisms, and the radio towers in *Marvel’s Spider-Man* on PS4 inspired the waveform puzzle. I tried out stories about time travel and disaster response before settling on a spy mission. The [radio dialogue](end-to-end/radio-script.json) gave the patch panel a purpose. Ellis can see your signal, but he can't hear you. You have to build the connection to warn him.

I wanted the difficulty to build in three steps. First you **match** two shapes by eye. Then you **deduce** a wheel setting from two clues. Finally you **route** four signals, where using a port for one signal takes it away from the others.

[<img src="design-assets/11-transmission-storyboard-v4.png" width="640" alt="Six storyboard panels tracing the signal through the decoder to the patch cables">](receiver-decoder-storyboard.md)

*AI-generated storyboard, Nov 18. Each successful tune reveals one clue. Solving the wheel unlocks the encrypted dispatches.*

### Why did the decoder need two clues?

My [earlier calibration card](design-assets/09-transmission-storyboard-v2.png) told players to line up Square with 6. That one instruction set every symbol on the wheel. I'd given away the puzzle.

I replaced the card with two checks. Triangle needs an odd number. Moon needs a number between 3 and 6, excluding both endpoints. Each clue leaves more than one possibility, but together they allow just one alignment. I mounted the disk directly on a [rotary encoder](fabrication/decoder/) so players could turn the wheel and press it to submit their answer.

[Briefcase layout](design-assets/02-briefcase-layout.svg) · [All four storyboard drafts](receiver-decoder-storyboard.md#storyboard-drafts)

### Could a player follow the clues?

<img src="paper-prototype/experiment-media/IMG_7142.jpg" width="30%" alt="Ani reading the diagnostic records beside the paper decoder"> <img src="paper-prototype/experiment-media/IMG_7145.jpg" width="30%" alt="Short wires standing in for cables on the printed panel"> <img src="waveform/experiment-media/IMG_7146.jpg" width="30%" alt="Testing waveform matching with a tablet and keyboard">

I gave Ani a printed wheel, clues and short wires to stand in for patch cables. He got stuck moving from the decoder to the patch panel. The legend and port table both used numbers, and he needed a hint about which to read. He suggested moving clues closer to where he needed them.

That changed how I laid out the information. I put the decoder legend and port table side by side on one operator reference sheet. Players could check a symbol and look up its destination without shuffling pages.

[Paper test and photos](paper-prototype/experiment.md) · [Early feedback](paper-prototype/test-notes.md)

### Could the hardware read a solution?

I started with four sockets. Swapping two cables changed the detected pairs from A–B and C–D to A–D and C–B. That gave me a way to check the wiring before building the eight-socket version.

<img src="media/socket-test.jpg" width="36%" alt="Four loose sockets wired to the Pi through clips and a breadboard"> <img src="patch-panel/experiment-media/IMG_7170.jpg" width="36%" alt="Paper wheel, joystick, Pi and eight sockets mounted on cardboard">

*Loose sockets became a cardboard transmitter. I kept the paper symbols on the rotating dial before laser-cutting the wheel and panels.*

[Watch the 16-second patch test](patch-panel/experiment-media/IMG_7173-clip.mp4) · [Bench notes and photos](patch-panel/experiment.md) · [Patch scanner code](end-to-end/pi.py)

## User testing

### Classroom playtests

| Classroom playtest videos | What to watch for |
| --- | --- |
| [▶ Receiver · 7 seconds](media/receiver-test.mp4?raw=true) | A player adjusts the joystick while watching the waves on the small display. The console shows Signal 2 of 2. |
| [▶ Decoder · 48 seconds](media/decoder-test.mp4?raw=true) | Another player turns the wooden wheel, pauses to check the two clues on the console, then tries a different setting. |

In the [final demo](https://drive.google.com/file/d/1dFHQRno1gXSgQ99kRq1heseiZWXjcY4A/view?usp=share_link), I walk a participant through the game and they try the controls.

In the [early receiver test](waveform/experiment.md), Ani used arrow keys to change the spacing and height of the wave. At the presentation, classmates used a joystick to adjust spacing while listening through a handset. I wanted to see whether they could tell when they had matched a signal.

<img src="media/first-signal.jpg" width="34%" alt="A player holding the handset as the console shows Signal 1 of 2"> <img src="media/second-signal.jpg" width="25.5%" alt="Another player using the joystick as the console shows Signal 2 of 2"> <img src="media/decoder-playtest.jpg" width="34%" alt="A third player turning the wooden decoder wheel while the console displays both clues">

*From left to right, two players tune the first and second signals in separate playtests. A third player uses the two clues on the console to set the decoder wheel.*

People liked the look of the game and the feedback they got as they handled each control. Most figured out the receiver. Some paused at the wheel, unsure how to continue. The patch panel was the hardest, as I intended, but I wanted the challenge to come from working out the connections. Players were also trying to figure out **which tool to use next**.

When I stood nearby and watched someone play alone, they seemed to feel rushed. My rough estimate was that figuring out all three puzzles took about ten minutes.

### What I changed after the presentation

| What got in the way | What the game does now |
| --- | --- |
| The waves looked aligned, but players still had to release the joystick. | The signal locks as soon as the spacing matches. |
| Some players stalled after tuning. | The console asks them to satisfy both checks with the wheel and press the dial. |
| Patching meant comparing dispatches, wheel symbols and two tables. | Both dispatches stay visible. A prompt points to the handout, and the console reminds players of the solved wheel setting if it moves. |
| Visitors needed a clear start and finish. | Green starts an eight-minute round. The radio announces the ending and the game explains how to restart. |

[Presentation build](https://github.com/jontumalle/Interactive-Lab-Hub/tree/e42708769614dbe16b6f27f2727a97cea85562c4/Final%20Project/end-to-end) · [Dec 8 changes](https://github.com/jontumalle/Interactive-Lab-Hub/commit/ff070a4444065ec4f13f54e251732ad46284a3a9) · [Dec 10 refinements](https://github.com/jontumalle/Interactive-Lab-Hub/commit/828a110086dacd25ba50a977b60084014e672a4d)

### Two-player test

After adding the countdown, I watched two people play the updated game together.

<img src="media/timed-pair.jpg" width="400" alt="Two players leaning over the tabletop game, one using the receiver joystick while the other looks on">

*The pair at the receiver, with the decoder and patch panel on either side.*

My favorite moment came at the last puzzle. They were laughing as they worked out the cable connections together. The countdown seemed to give them a reason to try an idea even when they weren't sure it would work. For this pair, that was a success. The pressure became part of the fun.

## Build archive

Start with the [current Pi setup and gameplay guide](end-to-end/README.md). It covers pin assignments, dependencies, startup, wheel calibration and tests.

| Step | Files |
| --- | --- |
| Make the controls | [Receiver](fabrication/receiver/) · [Decoder](fabrication/decoder/) · [Transmitter](fabrication/patch-panel/) · [Build guide PDF](fabrication/build-guide.pdf) |
| Wire the panel | [Solder guide](fabrication/patch-panel/solder-guide.md) · [GPIO map](end-to-end/README.md#hardware-and-launch) |
| Print the references | [Combined operator reference](fabrication/patch-panel/transmitter-reference-panel.svg) or [player sheets](output/pdf/last-transmission-player-templates.pdf) — handout on page 5, port register on page 7 |
| Run and verify | [Application and audio](end-to-end/) · [Game rules](end-to-end/game.py) · [Tests](end-to-end/test_game.py) |

The [briefcase plans](fabrication/case/) are optional for the tabletop setup.

**Earlier designs.** The [concept worksheet](01-concept-and-paper-test.md) and [design specification](design-document.md) document AI-assisted development. The [editable diagrams](design-assets/), [diagram generator](generate_design_diagrams.py), [paper kit](paper-prototype/) and [receiver simulator](waveform/) preserve earlier versions.

## Reflection

I worked solo on the puzzle design, electronics, software, fabrication and documentation. Ani and my classmates helped playtest the game. I submitted the work distribution questionnaire separately.

I wanted players to have that moment when they figure out how something works and the whole puzzle clicks. If I had to explain every step, the game couldn't stand on its own. If I explained too much on screen, I took away the discovery. The wheel helped me find the balance. I can tell players when to turn it and when to press it, and still leave them to figure out which setting satisfies both clues.

I also underestimated how quickly I'd run out of first-time players. I could change the solution, but someone who had already played would still know what to do with the wheel. Next time I'd recruit both occasional puzzle players and enthusiasts up front and save fresh testers for each revision.

Watching that pair made me curious about how much of their willingness to experiment came from the clock and how much came from having a partner. Next time I'd compare solo players and pairs with and without the eight-minute countdown, and record how quickly they try their first connection and whether they finish.
