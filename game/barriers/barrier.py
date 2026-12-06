
"""A destructible barrier for R3."""

import pygame
import settings


class Barrier(pygame.sprite.Sprite):

    def __init__(self, x, y):
        super().__init__()

        self.image = pygame.Surface(
            (settings.BARRIER_WIDTH, settings.BARRIER_HEIGHT),
            pygame.SRCALPHA
        )
        self.image.fill(settings.GREEN)

        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)

        self.mask = pygame.mask.from_surface(self.image)

    def hit(self, point, from_above):
        if not self.is_solid_at(point):
            return

        x = int(point[0] - self.rect.x)
        y = int(point[1] - self.rect.y)

        radius = settings.BARRIER_BITE_SIZE

        pygame.draw.circle(self.image, (0, 0, 0, 0), (x, y), radius)

        if from_above:
            y += 2
        else:
            y -= 2

        pygame.draw.circle(
            self.image, (0, 0, 0, 0), (x, y), max(1, radius - 1)
        )

        self.mask = pygame.mask.from_surface(self.image)

    def is_solid_at(self, point):
        if not self.rect.collidepoint(point):
            return False

        x = int(point[0] - self.rect.x)
        y = int(point[1] - self.rect.y)

        return bool(self.mask.get_at((x, y)))

    def erase_overlap(self, rect):
        overlap = self.rect.clip(rect)

        if overlap.width == 0 or overlap.height == 0:
            return

        overlap.x -= self.rect.x
        overlap.y -= self.rect.y

        self.image.fill((0, 0, 0, 0), overlap)
        self.mask = pygame.mask.from_surface(self.image)

    def is_destroyed(self):
        return self.mask.count() == 0
