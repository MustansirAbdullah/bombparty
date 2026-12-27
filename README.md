# Bombparty

A fast word game for Windows, made with Python and pygame. The bomb shows two letters. Type a word that contains them before the fuse burns down.

> **This is a legacy project.** I started it in 2023, when I was still figuring out how to turn a Python script into an exe. The original build that survives is from June 2024. I'm now putting it on GitHub, starting with the original script as it was.

## How to play

Press `Space` to start, type a word and press `Enter`.

- Words need at least 4 letters and must contain the given letters.
- You have 10 seconds for each word, and score one point per letter.
- You have 3 lives. Running out of time or entering an invalid word costs one.
- On the game over screen, `R` retries and `Q` quits.

## Run from source

Tested with Python 3.13.

```powershell
git clone https://github.com/MustansirAbdullah/bombparty.git
cd bombparty
pip install -r requirements.txt
python bombparty.py
```

## Credits

- Inspired by the BombParty word game.
- Font: [Billy](https://joines.gumroad.com/l/billy2) by Claire Joines, free for non-profit use. Commercial use needs a paid license from the author.
- Word list: [dwyl/english-words](https://github.com/dwyl/english-words), public domain (Unlicense).
- Built with [pygame](https://www.pygame.org/).
