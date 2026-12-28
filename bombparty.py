import pygame
import random
from collections import Counter

class BombpartyGame:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()

        self.WIDTH, self.HEIGHT = 800, 600
        self.screen = pygame.display.set_mode((self.WIDTH, self.HEIGHT))
        pygame.display.set_caption("Bombparty")

        self.load_assets()
        self.high_score = 0  # kept across retries
        self.initialize_game_variables()

    def load_assets(self):
        # Colors
        self.WHITE = (255, 255, 255)
        self.BLACK = (0, 0, 0)
        self.RED = (255, 0, 0)

        # Custom Fonts
        custom_font_path = 'Billy_2.0.ttf'  # Replace with your font path
        self.font = pygame.font.Font(custom_font_path, 36)
        self.big_font = pygame.font.Font(custom_font_path, 72)
        self.game_over_font = pygame.font.Font(custom_font_path, 64)

        # Images
        self.heart_image = pygame.image.load("heart.png")
        self.heart_image = pygame.transform.scale(self.heart_image, (30, 30))

        # Sounds
        self.correct_sound = pygame.mixer.Sound("correct.wav")
        self.wrong_sound = pygame.mixer.Sound("wrong.wav")
        self.game_over_sound = pygame.mixer.Sound("game_over.wav")
        self.correct_sound.set_volume(0.25)
        self.wrong_sound.set_volume(0.40)
        self.game_over_sound.set_volume(0.20)

        # Load words
        with open("words.txt", "r") as file:
            self.word_list = [word.lower() for word in file.read().splitlines()]

        self.calculate_bigram_frequencies()

    def calculate_bigram_frequencies(self):
        bigram_counts = Counter()
        for word in self.word_list:
            for i in range(len(word) - 1):
                bigram = word[i:i+2]
                if bigram.isalpha():
                    bigram_counts[bigram] += 1

        total_bigrams = sum(bigram_counts.values())
        self.bigram_frequencies = {bigram: count / total_bigrams for bigram, count in bigram_counts.items()}
        self.bigrams = list(self.bigram_frequencies.keys())
        self.weights = list(self.bigram_frequencies.values())

    def initialize_game_variables(self):
        self.current_word = ""
        self.timer_start = 10
        self.timer = self.timer_start
        self.score = 0
        self.used_words = set()
        self.lives = 3
        self.given_letters = ""
        self.game_over = False

    def reset_round(self):
        self.given_letters = random.choices(self.bigrams, self.weights, k=1)[0]
        self.timer = self.timer_start
        self.current_word = ""

    def lose_life(self):
        self.lives -= 1
        self.play_sound(self.wrong_sound)
        if self.lives <= 0:
            self.play_sound(self.game_over_sound)
            self.game_over = True
            if self.score > self.high_score:
                self.high_score = self.score
        else:
            self.reset_round()

    def play_sound(self, sound):
        if sound:
            sound.play()

    def draw_screen(self):
        self.screen.fill(self.WHITE)
        
        letters_text = self.big_font.render(self.given_letters, True, self.BLACK)
        self.screen.blit(letters_text, (self.WIDTH // 2 - letters_text.get_width() // 2, self.HEIGHT // 3))
        
        timer_text = self.font.render(f"Time: {self.timer:.1f}", True, self.RED)
        self.screen.blit(timer_text, (self.WIDTH - 150, 50))
        
        word_text = self.font.render(self.current_word, True, self.BLACK)
        self.screen.blit(word_text, (self.WIDTH // 2 - word_text.get_width() // 2, self.HEIGHT // 2))
        
        for i in range(self.lives):
            self.screen.blit(self.heart_image, (50 + i * 40, 50))
        
        score_text = self.font.render(f"Score: {self.score}", True, self.BLACK)
        self.screen.blit(score_text, (50, 100))
        
        high_score_text = self.font.render(f"High Score: {self.high_score}", True, self.BLACK)
        self.screen.blit(high_score_text, (self.WIDTH - 250, 100))
        
        pygame.display.flip()

    def game_over_screen(self):
        self.screen.fill(self.WHITE)
        game_over_text = self.game_over_font.render("Game Over!", True, self.RED)
        score_text = self.font.render(f"Final Score: {self.score}", True, self.BLACK)
        high_score_text = self.font.render(f"High Score: {self.high_score}", True, self.BLACK)
        retry_text = self.font.render("Press R to Retry or Q to Quit", True, self.BLACK)
        
        self.screen.blit(game_over_text, (self.WIDTH // 2 - game_over_text.get_width() // 2, self.HEIGHT // 2 - 100))
        self.screen.blit(score_text, (self.WIDTH // 2 - score_text.get_width() // 2, self.HEIGHT // 2))
        self.screen.blit(high_score_text, (self.WIDTH // 2 - high_score_text.get_width() // 2, self.HEIGHT // 2 + 50))
        self.screen.blit(retry_text, (self.WIDTH // 2 - retry_text.get_width() // 2, self.HEIGHT // 2 + 100))
        
        pygame.display.flip()

    def is_valid_word(self, word):
        return len(word) > 3 and word.lower() in self.word_list and self.given_letters.lower() in word.lower()

    def start_screen(self):
        self.screen.fill(self.WHITE)
        title_text = self.big_font.render("Bombparty", True, self.BLACK)
        self.screen.blit(title_text, (self.WIDTH // 2 - title_text.get_width() // 2, 100))
        
        rules = [
            "Rules:",
            "1. Type words containing the given letters",
            "2. Words must be longer than 3 letters",
            "3. You have 10 seconds for each word",
            "4. Lose a life if you run out of time or enter an invalid word",
            "5. Game ends when you lose all 3 lives",
            "",
            "Press SPACE to start the game"
        ]
        
        for i, rule in enumerate(rules):
            rule_text = self.font.render(rule, True, self.BLACK)
            self.screen.blit(rule_text, (self.WIDTH // 2 - rule_text.get_width() // 2, 200 + i * 40))
        
        pygame.display.flip()
        
        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return False
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    waiting = False
        return True

    def run(self):
        clock = pygame.time.Clock()
        running = True

        if not self.start_screen():
            return

        self.reset_round()
        clock.tick()  # don't count time spent on the start screen

        while running:
            if self.game_over:
                clock.tick(30)  # keep the clock moving so a retry starts with a full timer
                self.game_over_screen()
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        running = False
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_r:
                            self.initialize_game_variables()
                            self.reset_round()
                        if event.key == pygame.K_q:
                            running = False
            else:
                dt = clock.tick(30) / 1000
                self.timer -= dt

                if self.timer <= 0:
                    self.lose_life()

                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        running = False
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_RETURN:
                            if self.current_word.lower() in self.used_words:
                                self.current_word = ""  # no life lost, but try another word
                            elif self.is_valid_word(self.current_word):
                                self.used_words.add(self.current_word.lower())
                                self.play_sound(self.correct_sound)
                                self.score += len(self.current_word)
                                self.reset_round()
                            else:
                                self.lose_life()
                        elif event.key == pygame.K_BACKSPACE:
                            self.current_word = self.current_word[:-1]
                        elif event.unicode.isalpha():
                            self.current_word += event.unicode

                self.draw_screen()

        pygame.quit()

if __name__ == "__main__":
    game = BombpartyGame()
    game.run()
