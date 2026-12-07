
"""Standalone demonstration of the R3 barrier system."""

import pygame
import settings

from game.barriers import build_barriers
from game.collisions import bullets_vs_barriers


class DemoBullet(pygame.sprite.Sprite):
    """Temporary projectile used for barrier testing."""

    def __init__(self, x, y, owner):
        super().__init__()

        self.owner = owner
        self.image = pygame.Surface((4, 10))
        self.image.fill(settings.WHITE)
        self.rect = self.image.get_rect(center=(x, y))

        self.velocity = -300 if owner == "player" else 300
        self.y = float(self.rect.y)

    def update(self, dt):
        self.y += self.velocity * dt
        self.rect.y = round(self.y)

        if self.rect.bottom < 0:
            self.kill()

        if self.rect.top > settings.SCREEN_HEIGHT:
            self.kill()


def main():
    pygame.init()

    screen = pygame.display.set_mode(
        (settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT)
    )

    pygame.display.set_caption("R3 Barrier Demonstration")

    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 24)

    barriers = build_barriers(
        settings.SCREEN_WIDTH, settings.BARRIER_Y
    )

    bullets = pygame.sprite.Group()

    running = True

    while running:
        dt = clock.tick(settings.FPS) / 1000

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    running = False

                if event.key == pygame.K_r:
                    barriers = build_barriers(
                        settings.SCREEN_WIDTH,
                        settings.BARRIER_Y
                    )
                    bullets.empty()

            if event.type == pygame.MOUSEBUTTONDOWN:
                x = event.pos[0]

                if event.button == 1:
                    bullets.add(
                        DemoBullet(
                            x,
                            settings.SCREEN_HEIGHT - 20,
                            "player"
                        )
                    )

                if event.button == 3:
                    bullets.add(
                        DemoBullet(x, 80, "invader")
                    )

        bullets.update(dt)

        bullets_vs_barriers((bullets,), barriers)

        screen.fill(settings.BLACK)

        barriers.draw(screen)
        bullets.draw(screen)

        instructions = [
            "R3 - Destructible Barriers",
            "Left click: Player bullet",
            "Right click: Invader bullet",
            "R: Reset barriers | ESC: Exit",
            f"Remaining barriers: {len(barriers)}"
        ]

        for i, instruction in enumerate(instructions):
            text = font.render(
                instruction, True, settings.WHITE
            )
            screen.blit(text, (20, 15 + i * 24))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()

