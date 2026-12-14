"""VOID HUNTER — entry point."""
import asyncio          # <-- TAMBAHAN DI ATAS (bagian import)
import pygame
from game import settings
from game.game import Game


async def main():       # <-- DIUBAH: tambah "async"
    pygame.init()
    pygame.display.set_caption(settings.TITLE)
    screen = pygame.display.set_mode((settings.WIDTH, settings.HEIGHT))
    pygame.mouse.set_visible(True)

    game = Game(screen)
    await game.run()    # <-- DIUBAH: tambah "await"

    pygame.quit()


if __name__ == "__main__":
    asyncio.run(main()) # <-- DIUBAH di PALING BAWAH: pakai asyncio.run()