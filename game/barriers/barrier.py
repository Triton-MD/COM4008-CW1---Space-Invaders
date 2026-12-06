
"""One barrier: its surface, mask and erosion on hit (R3).

Uses pixel erosion to gradually destroy the barrier
when hit by a bullet.
"""

import pygame


class Barrier(pygame.sprite.Sprite):
    """A single destructible barrier."""

    def __init__(self, x, y):
        super().__init__()

        self.image = pygame.Surface((32, 32), pygame.SRCALPHA)
        self.image.fill((0, 255, 0))

        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)

        self.mask = pygame.mask.from_surface(self.image)

 
    def hit(self, point, from_above):
        if not self.is_solid_at(point):
            return

        x = int(point[0] - self.rect.x)
        y = int(point[1] - self.rect.y)

        pygame.draw.circle(self.image, (0, 0, 0, 0), (x, y), 4)

        if from_above:
            y += 2
        else:
            y -= 2

        pygame.draw.circle(self.image, (0, 0, 0, 0), (x, y), 3)

        self.mask = pygame.mask.from_surface(self.image)



    def is_solid_at(self, point):
        if not self.rect.collidepoint(point):
            return False

        x = point[0] - self.rect.x
        y = point[1] - self.rect.y

        return bool(self.mask.get_at((int(x), int(y))))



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

