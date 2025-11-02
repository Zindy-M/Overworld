import pygame
import sys
import os
from settings import *
from level import Level
from overworld import Overworld
from ui import UI

pygame.init()
screen = pygame.display.set_mode((screen_width, screen_height))
clock = pygame.time.Clock()

class Game:
    def __init__(self):
        self.max_level = 2
        self.max_health = 100
        self.cur_health = 100
        self.coins = 0

        current_dir = os.path.dirname(__file__)
        audio_dir = os.path.join(current_dir, 'audio')
        graphics_dir = os.path.join(current_dir, 'graphics', 'overworld')

        pygame.display.set_caption('Overworld')
        icon_path = os.path.join(graphics_dir, 'hat.png')
        if os.path.exists(icon_path):
            icon = pygame.image.load(icon_path).convert_alpha()
            pygame.display.set_icon(icon)
        else:
            print(f"[Warning] Icon missing: {icon_path}")

        level_music_path = os.path.join(audio_dir, 'level_music.wav')
        overworld_music_path = os.path.join(audio_dir, 'overworld_music.wav')
        if os.path.exists(level_music_path):
            self.level_bg_music = pygame.mixer.Sound(level_music_path)
        else:
            print(f"[Warning] Level music missing: {level_music_path}")
            self.level_bg_music = pygame.mixer.Sound(os.path.join(audio_dir, 'overworld_music.wav')) if os.path.exists(overworld_music_path) else None

        if os.path.exists(overworld_music_path):
            self.overworld_bg_music = pygame.mixer.Sound(overworld_music_path)
        else:
            print(f"[Warning] Overworld music missing: {overworld_music_path}")
            self.overworld_bg_music = None

        self.overworld = Overworld(0, self.max_level, screen, self.create_level)
        self.status = 'overworld'
        if self.overworld_bg_music:
            self.overworld_bg_music.play(loops=-1)

        self.ui = UI(screen)

    def create_level(self, current_level):
        self.level = Level(
            current_level,
            screen,
            self.create_overworld,
            self.change_coins,
            self.change_health
        )
        self.status = 'level'
        if self.overworld_bg_music:
            self.overworld_bg_music.stop()
        if self.level_bg_music:
            try:
                self.level_bg_music.play(loops=-1)
            except Exception:
                pass

    def create_overworld(self, current_level, new_max_level):
        if new_max_level > self.max_level:
            self.max_level = new_max_level
        self.overworld = Overworld(current_level, self.max_level, screen, self.create_level)
        self.status = 'overworld'
        if self.overworld_bg_music:
            self.overworld_bg_music.play(loops=-1)
        if self.level_bg_music:
            try:
                self.level_bg_music.stop()
            except Exception:
                pass

    def change_coins(self, amount):
        self.coins += amount

    def change_health(self, amount):
        self.cur_health += amount

    def check_game_over(self):
        if self.cur_health <= 0:
            self.cur_health = 100
            self.coins = 0
            self.max_level = 0
            self.overworld = Overworld(0, self.max_level, screen, self.create_level)
            self.status = 'overworld'
            if self.level_bg_music:
                try:
                    self.level_bg_music.stop()
                except Exception:
                    pass
            if self.overworld_bg_music:
                self.overworld_bg_music.play(loops=-1)

    def run(self):
        if self.status == 'overworld':
            self.overworld.run()
        else:
            self.level.run()
            self.ui.show_health(self.cur_health, self.max_health)
            self.ui.show_coins(self.coins)
            self.check_game_over()

if __name__ == "__main__":
    game = Game()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        screen.fill('grey')
        game.run()
        pygame.display.update()
        clock.tick(60)
