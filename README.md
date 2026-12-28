# Bombparty

A fast word game for Windows, made with Python and pygame. The bomb shows two letters. Type a word that contains them before the fuse burns down.

> **This is a legacy project.** I started it in 2023, when I was still figuring out how to turn a Python script into an exe. I'm now cleaning it up, starting with its bugs. The untouched script is in the first commit.

## How to play

Press `Space` to start, type a word and press `Enter`.

- Words need at least 4 letters and must contain the given letters.
- You have 10 seconds for each word, and score one point per letter.
- You have 3 lives. Running out of time or entering an invalid word costs one.
- You can't score the same word twice in a game.
- On the game over screen, `R` retries and `Q` quits.

## Run from source

Tested with Python 3.13.

```powershell
git clone https://github.com/MustansirAbdullah/bombparty.git
cd bombparty
pip install -r requirements.txt
python bombparty.py
```

## Fixed so far

- The high score no longer resets on every retry.
- Time spent on the start and game over screens no longer comes off the first timer.
- The same word can't be reused forever.
- The sounds are quieter.

## Credits

- Inspired by the BombParty word game.
- Font: [Billy](https://joines.gumroad.com/l/billy2) by Claire Joines
- Word list: [dwyl/english-words](https://github.com/dwyl/english-words), public domain (Unlicense).
- Built with [pygame](https://www.pygame.org/).
