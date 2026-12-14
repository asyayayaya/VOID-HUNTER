"""VOID HUNTER — entry point."""
import pygame
from game import settings
from game.game import Game


def main():
    pygame.init()
    pygame.display.set_caption(settings.TITLE)
    screen = pygame.display.set_mode((settings.WIDTH, settings.HEIGHT))
    pygame.mouse.set_visible(True)

    game = Game(screen)
    game.run()

    pygame.quit()


if __name__ == "__main__":
    main()