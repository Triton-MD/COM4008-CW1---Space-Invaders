
"""Creates and spaces the barriers across the screen."""

import pygame
import settings

from .barrier import Barrier


def build_barriers(screen_width, y, count=settings.BARRIER_COUNT):
    barriers = pygame.sprite.Group()

    if count <= 0:
        return barriers

    barrier_width = settings.BARRIER_WIDTH
    gap = (screen_width - barrier_width * count) / (count + 1)

    for i in range(count):
        x = gap + i * (barrier_width + gap)
        barriers.add(Barrier(int(x), y))

    return barriers
