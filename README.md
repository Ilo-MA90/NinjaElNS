# Ninja El

A Serenade Software game for the Nintendo Switch (homebrew). One level, a survival arena: you are the ninja, and
waves of enemies come in, more each wave. Survive as long as you can and go for a high score.

It runs on the Quagmire 3 engine (the same source, built with `-DNINJA_EL`): the same title music, menus, sounds
and ninja.

## Playing

- **Run:** D-pad or left stick.
- **Spring:** A or B. He crouches, then leaps about 49 px up and up to about 160 px across, and you can steer in the air.
- **Kick and chop:** ZR / R / ZL / L. One blow kills an enemy ninja or a bat.
- **Taunt:** Up or Y.
- **Pause / menu:** + and -.

Any hit costs a life. You have three lives, plus the one you're on, as in Quagmire. After a lost life you come back
at the middle with 2 seconds in which you can't be hurt, and that wave starts again.

- **Waves:** each wave has 4 + 2 × the wave number enemies (up to 24). Up to 3 + the wave number are in at once (up to 8).
- **Ninjas** come in on the floor you're standing on, because an enemy ninja only fights on its own floor. One left
  waiting on another floor goes away in a puff and comes back near you.
- **Bats** join from wave 2 and hang under the platforms.
- **Score:** points for each kill, plus a bonus of 500 × the wave number for each wave you clear.

The high score is kept on the SD card (`sdmc:/switch/NinjaEl/highscore.txt`) and shown on the title screen. A
game that beats it says NEW HIGH SCORE.

## Building (GitHub does it for you)

1. Make a new repository on GitHub called `NinjaEl`.
2. Upload everything in this folder: `src`, `switch`, `tools`, `levels`, `README.md`.
3. In the repository, make the folder `.github/workflows` and put `switch-workflow.yml` in it.
4. Go to the **Actions** tab, choose **Build Ninja El for Switch**, then press **Run workflow**.
5. When it finishes, download **NinjaEl-Switch**, and copy its `switch/NinjaEl` folder to your SD card's `switch` folder.

## What's where

- `levels/arena.q3l` is the arena. You can open it in the Quagmire 3 editor on the Mac. The line `survival` is
  what makes it the arena. Paste the edited file into `src/ninja_levels.inc`.
- `src/ninja_title.inc` is the title screen, in layers to animate. It's made by `tools/build_title.py` from the
  title art. The clouds drift, the stars twinkle and flare, a glint crosses the logo, the moon's glow swells, the
  castle windows flicker, mist creeps along the horizon, a ripple spreads now and then from the gate, and Press
  Start pulses.
- The game code is Quagmire 3's (`src`). The Ninja El parts are marked `NINJA_EL` in `app.cpp` and "Ninja El" in
  `world.cpp`.
