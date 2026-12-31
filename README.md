# Bombparty

A fast word game for Windows, made with Python and pygame. The bomb shows two letters. Type a word that contains them before the fuse burns down.

![Gameplay](docs/gameplay.png)

> **This is a legacy project.** I started it in 2023, when I was still figuring out how to turn a Python script into an exe. In December 2026 I fixed its bugs, gave it a new look and put it on GitHub. The [original script](bombparty_original.py) is still here, bugs included.

## How to play

| Key | Action |
| --- | --- |
| `Space` | Start |
| Letters, `Backspace` | Type your word |
| `Enter` | Submit |
| `R` / `Q` | Retry / quit, on the game over screen |

- Words need at least 4 letters and must contain the letters on the bomb, side by side and in order.
- You score one point per letter.
- You have 3 lives. Running out of time or submitting an invalid word costs one.
- You can't score the same word twice in a game.
- You start with 10 seconds. Each correct word takes 0.25 seconds off the next fuse, down to 4 seconds.

Your high score is saved in `highscore.txt`, next to the game.

| Start | Boom |
| --- | --- |
| ![Start screen](docs/start.png) | ![Explosion](docs/explosion.png) |

## Run from source

Tested with Python 3.13.

```powershell
git clone https://github.com/MustansirAbdullah/bombparty.git
cd bombparty
pip install -r requirements.txt
python bombparty.py
```

To play the original, run `python bombparty_original.py` from the same folder.

## How it works

- **Choosing letters:** the game counts how many words contain each letter pair, then picks pairs weighted by that count. Common pairs like "er" come up often. Pairs with fewer than 200 words never do.
- **Checking words:** the word list is loaded into a set, so lookups are instant even with hundreds of thousands of words.
- **Game states:** the game is always in one of four states: `start`, `playing`, `boom` or `over`. One loop handles input, updates and drawing for all of them.

Volume and difficulty settings are constants at the top of the `BombpartyGame` class.

## What changed from the original

| 2024 | 2026 |
| --- | --- |
| High score reset on every retry | Saved between games |
| Time spent on menus came off your first fuse | Menus don't affect the timer |
| The same word could be reused forever | Each word counts once |
| Always 10 seconds | The fuse gets shorter as you play |
| Black text on white | A bomb, burning fuse, explosions and screen shake |

The game over sound was also replaced, and the others are quieter.

## Known limits

- The word list is very broad, so it accepts some odd entries, like "aaaa" and "qwerty".

## Credits

- Inspired by the BombParty word game.
- Font: [Billy](https://joines.gumroad.com/l/billy2) by Claire Joines
- Word list: [dwyl/english-words](https://github.com/dwyl/english-words), public domain (Unlicense).
- Built with [pygame](https://www.pygame.org/).
