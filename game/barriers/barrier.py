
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
        """Erode the barrier at the impact point."""
        pass


    def is_solid_at(self, point):
        if not self.rect.collidepoint(point):
            return False

        x = point[0] - self.rect.x
        y = point[1] - self.rect.y

        return bool(self.mask.get_at((int(x), int(y))))


    def erase_overlap(self, rect):
        """Erase parts of the barrier overlapped by an invader."""
        pass

    def is_destroyed(self):
        """Check if the barrier is completely destroyed."""
        raise NotImplementedError
