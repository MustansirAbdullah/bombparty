import math
import os
import random
import sys
from collections import Counter

import pygame

# When packed into an exe, the assets are unpacked to a temp folder (_MEIPASS)
# but the high score has to live next to the exe so it is kept.
if getattr(sys, "frozen", False):
    SAVE_DIR = os.path.dirname(sys.executable)
    ASSET_DIR = getattr(sys, "_MEIPASS", SAVE_DIR)
else:
    SAVE_DIR = ASSET_DIR = os.path.dirname(os.path.abspath(__file__))

HIGH_SCORE_FILE = os.path.join(SAVE_DIR, "highscore.txt")


def asset(name):
    return os.path.join(ASSET_DIR, name)


class BombpartyGame:
    # Sound volumes, from 0.0 (silent) to 1.0 (full)
    CORRECT_VOLUME = 0.25
    WRONG_VOLUME = 0.40
    GAME_OVER_VOLUME = 0.20

    # Difficulty: each correct word makes the next fuse a bit shorter
    START_TIME = 10.0
    MIN_TIME = 4.0
    TIME_STEP = 0.25

    MIN_WORDS_PER_BIGRAM = 200  # skip letter pairs that are nearly impossible
    MAX_WORD_LENGTH = 30
    BOOM_TIME = 0.8  # pause while the bomb explodes

    def __init__(self):
        pygame.init()
        pygame.mixer.init()

        self.WIDTH, self.HEIGHT = 800, 600
        self.window = pygame.display.set_mode((self.WIDTH, self.HEIGHT))
        self.screen = pygame.Surface((self.WIDTH, self.HEIGHT))  # drawn here first, so it can shake
        pygame.display.set_caption("Bombparty")
        pygame.key.set_repeat(400, 40)  # hold backspace to delete

        self.load_assets()
        self.high_score = self.load_high_score()
        self.initialize_game_variables()
        self.state = "start"  # start, playing, boom, over

    # ---------- Setup ----------

    def load_assets(self):
        # Colors
        self.BACKGROUND = (28, 27, 46)
        self.WHITE = (245, 243, 235)
        self.GREY = (160, 158, 185)
        self.RED = (255, 92, 82)
        self.GREEN = (110, 225, 135)
        self.YELLOW = (255, 208, 80)
        self.ORANGE = (255, 140, 50)
        self.BOMB = (62, 61, 88)
        self.BOMB_LIGHT = (98, 97, 130)

        # Fonts
        font_path = asset("Billy_2.0.ttf")
        self.font = pygame.font.Font(font_path, 36)
        self.word_font = pygame.font.Font(font_path, 56)
        self.big_font = pygame.font.Font(font_path, 84)

        # Images
        heart = pygame.image.load(asset("heart.png")).convert_alpha()
        self.heart_image = pygame.transform.smoothscale(heart, (48, 48))

        # Sounds
        self.correct_sound = self.load_sound("correct.wav", self.CORRECT_VOLUME)
        self.wrong_sound = self.load_sound("wrong.wav", self.WRONG_VOLUME)
        self.game_over_sound = self.load_sound("game_over.wav", self.GAME_OVER_VOLUME)

        # Words (a set makes lookups instant)
        with open(asset("words.txt"), "r") as file:
            words = {word.strip().lower() for word in file}
        self.words = {word for word in words if len(word) > 3 and word.isalpha()}

        self.calculate_bigram_frequencies()

    def load_sound(self, name, volume):
        sound = pygame.mixer.Sound(asset(name))
        sound.set_volume(volume)
        return sound

    def calculate_bigram_frequencies(self):
        counts = Counter()
        for word in self.words:
            counts.update({word[i:i + 2] for i in range(len(word) - 1)})

        playable = {b: n for b, n in counts.items() if n >= self.MIN_WORDS_PER_BIGRAM}
        self.bigrams = list(playable.keys())
        self.weights = list(playable.values())

    def load_high_score(self):
        try:
            with open(HIGH_SCORE_FILE, "r") as file:
                return int(file.read())
        except (OSError, ValueError):
            return 0

    def save_high_score(self):
        try:
            with open(HIGH_SCORE_FILE, "w") as file:
                file.write(str(self.high_score))
        except OSError:
            pass  # read-only folder: the score just isn't kept

    def initialize_game_variables(self):
        self.score = 0
        self.lives = 3
        self.words_solved = 0
        self.used_words = set()
        self.new_high_score = False
        self.particles = []
        self.popups = []
        self.shake = 0.0
        self.time = 0.0
        self.boom_timer = 0.0
        self.reset_round()

    # ---------- Game rules ----------

    def round_time(self):
        return max(self.MIN_TIME, self.START_TIME - self.words_solved * self.TIME_STEP)

    def reset_round(self):
        self.given_letters = random.choices(self.bigrams, self.weights, k=1)[0]
        self.timer_start = self.round_time()
        self.timer = self.timer_start
        self.current_word = ""

    def start_game(self):
        self.initialize_game_variables()
        self.state = "playing"

    def is_valid_word(self, word):
        return word in self.words and self.given_letters in word

    def submit_word(self):
        word = self.current_word.lower()
        if word in self.used_words:
            # No life lost, but you have to think of another one
            self.add_popup("Already used!", self.YELLOW)
            self.current_word = ""
        elif self.is_valid_word(word):
            self.correct_sound.play()
            self.used_words.add(word)
            self.score += len(word)
            self.words_solved += 1
            self.add_popup(f"+{len(word)}", self.GREEN)
            self.burst(self.bomb_center(), [self.GREEN, self.WHITE], 25, 220)
            self.reset_round()
        else:
            self.lose_life("Not a valid word!")

    def lose_life(self, reason):
        self.lives -= 1
        self.state = "boom"
        self.boom_timer = self.BOOM_TIME
        self.shake = 1.0
        self.add_popup(reason, self.RED)
        self.burst(self.bomb_center(), [self.RED, self.ORANGE, self.YELLOW, self.GREY], 110, 480)

        if self.lives > 0:
            self.wrong_sound.play()
        else:
            self.game_over_sound.play()
            if self.score > self.high_score:
                self.high_score = self.score
                self.new_high_score = True
                self.save_high_score()

    # ---------- Effects ----------

    def add_popup(self, text, color):
        self.popups = [{"text": text, "color": color, "life": 1.0}]

    def burst(self, position, colors, amount, speed):
        for _ in range(amount):
            angle = random.uniform(0, math.tau)
            velocity = random.uniform(0.15, 1.0) * speed
            life = random.uniform(0.3, 0.8)
            self.particles.append({
                "x": position[0], "y": position[1],
                "vx": math.cos(angle) * velocity, "vy": math.sin(angle) * velocity,
                "life": life, "max_life": life,
                "size": random.uniform(3, 9), "color": random.choice(colors),
            })

    def update_effects(self, dt):
        self.time += dt
        self.shake = max(0.0, self.shake - dt * 2)

        for p in self.particles:
            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
            p["vy"] += 350 * dt  # gravity
            p["life"] -= dt
        self.particles = [p for p in self.particles if p["life"] > 0]

        for popup in self.popups:
            popup["life"] -= dt
        self.popups = [p for p in self.popups if p["life"] > 0]

    # ---------- Update and input ----------

    def update(self, dt):
        self.update_effects(dt)
        if self.state == "playing":
            self.timer -= dt
            if self.timer <= 0:
                self.timer = 0
                self.lose_life("Time's up!")
        elif self.state == "boom":
            self.boom_timer -= dt
            if self.boom_timer <= 0:
                if self.lives <= 0:
                    self.state = "over"
                else:
                    self.reset_round()
                    self.state = "playing"

    def handle_event(self, event):
        """Returns False when the game should close."""
        if event.type == pygame.QUIT:
            return False
        if event.type != pygame.KEYDOWN:
            return True

        if self.state == "start":
            if event.key == pygame.K_SPACE:
                self.start_game()
        elif self.state == "over":
            if event.key == pygame.K_r:
                self.start_game()
            elif event.key == pygame.K_q:
                return False
        elif self.state == "playing":
            if event.key == pygame.K_RETURN:
                self.submit_word()
            elif event.key == pygame.K_BACKSPACE:
                self.current_word = self.current_word[:-1]
            elif event.unicode.isalpha() and len(self.current_word) < self.MAX_WORD_LENGTH:
                self.current_word += event.unicode.lower()
        return True

    # ---------- Drawing ----------

    def draw_text(self, text, font, color, y, x=None, align="center"):
        """Draws text, shrinking it if it is too wide for the window."""
        image = font.render(text, True, color)
        max_width = self.WIDTH - 60
        if image.get_width() > max_width:
            height = int(image.get_height() * max_width / image.get_width())
            image = pygame.transform.smoothscale(image, (max_width, height))
        rect = image.get_rect(centery=y)
        setattr(rect, {"center": "centerx", "left": "left", "right": "right"}[align],
                self.WIDTH // 2 if x is None else x)
        self.screen.blit(image, rect)
        return rect

    def bomb_center(self):
        return self.WIDTH // 2, 290

    def danger(self):
        """0 while there is plenty of time, rising to 1 as the last 3 seconds run out."""
        return max(0.0, min(1.0, 1 - self.timer / 3))

    def draw_bomb(self, center, letters, fuse_left, danger=0.0):
        x, y = center
        # The bomb trembles and swells as time runs out
        x += math.sin(self.time * 55) * 5 * danger
        y += math.cos(self.time * 47) * 3 * danger
        radius = 105 + math.sin(self.time * (4 + 10 * danger)) * (2 + 4 * danger)

        # Fuse: a curve that gets shorter from the far end
        start, bend, end = (x + 55, y - 105), (x + 85, y - 185), (x + 175, y - 150)
        steps = max(1, int(40 * fuse_left))
        points = []
        for i in range(steps + 1):
            t = i / 40
            points.append(tuple((1 - t) ** 2 * a + 2 * (1 - t) * t * b + t ** 2 * c
                                for a, b, c in zip(start, bend, end)))
        for point in points:
            pygame.draw.circle(self.screen, (205, 175, 130), point, 4)

        # Body
        neck = [(x + 24, y - 104), (x + 58, y - 122), (x + 84, y - 84), (x + 50, y - 66)]
        pygame.draw.polygon(self.screen, self.BOMB_LIGHT, neck)
        body = tuple(int(a + (b - a) * danger * 0.6) for a, b in zip(self.BOMB, (215, 50, 50)))
        pygame.draw.circle(self.screen, body, (x, y), radius)
        pygame.draw.circle(self.screen, self.BOMB_LIGHT, (x, y), radius, 4)
        pygame.draw.ellipse(self.screen, self.BOMB_LIGHT, (x - 68, y - 72, 36, 24))

        # Spark
        tip = points[-1]
        for i in range(8):
            angle = i * math.tau / 8 + self.time * 6
            length = random.uniform(9, 20)
            pygame.draw.line(self.screen, random.choice([self.YELLOW, self.ORANGE]), tip,
                             (tip[0] + math.cos(angle) * length, tip[1] + math.sin(angle) * length), 3)
        pygame.draw.circle(self.screen, self.WHITE, tip, 5)

        if letters:
            self.draw_text(letters.upper(), self.big_font, self.WHITE, y, x=x)

    def draw_effects(self):
        for p in self.particles:
            size = p["size"] * p["life"] / p["max_life"]
            pygame.draw.circle(self.screen, p["color"], (p["x"], p["y"]), size)
        for popup in self.popups:
            self.draw_text(popup["text"], self.word_font, popup["color"],
                           435 - (1 - popup["life"]) * 25)

    def draw_word(self):
        """Shows the typed word with the required letters highlighted."""
        word, letters = self.current_word, self.given_letters
        y = 500
        pygame.draw.line(self.screen, self.BOMB_LIGHT, (200, y + 38), (600, y + 38), 3)
        if not word:
            self.draw_text(f"Type a word with {letters.upper()}", self.font, self.GREY, y)
            return

        index = word.find(letters)
        if index < 0:
            pieces = [(word, self.WHITE)]
        else:
            end = index + len(letters)
            pieces = [(word[:index], self.WHITE), (word[index:end], self.GREEN), (word[end:], self.WHITE)]
        images = [self.word_font.render(text, True, color) for text, color in pieces if text]

        line = pygame.Surface((sum(i.get_width() for i in images), images[0].get_height()), pygame.SRCALPHA)
        x = 0
        for image in images:
            line.blit(image, (x, 0))
            x += image.get_width()
        if line.get_width() > self.WIDTH - 60:
            scale = (self.WIDTH - 60) / line.get_width()
            line = pygame.transform.smoothscale(line, (self.WIDTH - 60, int(line.get_height() * scale)))
        self.screen.blit(line, line.get_rect(center=(self.WIDTH // 2, y)))

    def draw_game(self):
        for i in range(self.lives):
            self.screen.blit(self.heart_image, (24 + i * 42, 20))
        self.draw_text(f"Score: {self.score}", self.font, self.WHITE, 90, x=30, align="left")
        self.draw_text(f"Best: {max(self.score, self.high_score)}", self.font, self.GREY, 90,
                       x=self.WIDTH - 30, align="right")
        color = self.RED if self.timer < 3 else self.WHITE
        self.draw_text(f"{self.timer:.1f}", self.font, color, 44, x=self.WIDTH - 30, align="right")

        if self.state == "playing":
            self.draw_bomb(self.bomb_center(), self.given_letters,
                           self.timer / self.timer_start, self.danger())
            self.draw_word()
        self.draw_effects()

    def draw_start(self):
        self.draw_text("Bombparty", self.big_font, self.WHITE, 60)
        self.draw_bomb((self.WIDTH // 2 - 30, 275), "", 1.0)
        rules = [
            "Type a word containing the letters on the bomb",
            "4 letters or more, and no repeats",
            "Run out of time or get it wrong: lose a life",
            "The fuse gets shorter as you go!",
        ]
        for i, rule in enumerate(rules):
            self.draw_text(rule, self.font, self.GREY, 415 + i * 36)
        if self.time % 1 < 0.65:
            self.draw_text("Press SPACE to start", self.font, self.YELLOW, 570)

    def draw_game_over(self):
        self.draw_text("Game Over!", self.big_font, self.RED, 170)
        self.draw_text(f"Final score: {self.score}", self.word_font, self.WHITE, 275)
        if self.new_high_score:
            self.draw_text("New high score!", self.font, self.YELLOW, 335)
        else:
            self.draw_text(f"High score: {self.high_score}", self.font, self.GREY, 335)
        self.draw_text(f"Words solved: {self.words_solved}", self.font, self.GREY, 380)
        self.draw_text("Press R to retry or Q to quit", self.font, self.WHITE, 470)
        self.draw_effects()

    def draw(self):
        self.screen.fill(self.BACKGROUND)
        if self.state == "start":
            self.draw_start()
        elif self.state == "over":
            self.draw_game_over()
        else:
            self.draw_game()

        offset = (random.uniform(-14, 14) * self.shake, random.uniform(-14, 14) * self.shake)
        self.window.fill(self.BACKGROUND)
        self.window.blit(self.screen, offset)
        pygame.display.flip()

    # ---------- Main loop ----------

    def run(self):
        clock = pygame.time.Clock()
        running = True
        while running:
            # The cap stops a frozen or dragged window from eating the timer
            dt = min(clock.tick(60) / 1000, 0.1)
            for event in pygame.event.get():
                if not self.handle_event(event):
                    running = False
            self.update(dt)
            self.draw()
        pygame.quit()


if __name__ == "__main__":
    game = BombpartyGame()
    game.run()
