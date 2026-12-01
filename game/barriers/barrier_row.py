
"""Creates and spaces the four barriers across the screen."""

import pygame
from .barrier import Barrier


def build_barriers(screen_width, y, count=4):
    barriers = pygame.sprite.Group()

    barrier_width = 32
    gap = (screen_width - barrier_width * count) / (count + 1)

    for i in range(count):
        x = gap + i * (barrier_width + gap)
        barriers.add(Barrier(int(x), y))

    return barriers

