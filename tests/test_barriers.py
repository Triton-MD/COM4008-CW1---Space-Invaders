
"""Tests for R3: destructible barriers."""

import importlib
import pygame
import settings

from game.barriers import Barrier, build_barriers
from game.collisions import bullets_vs_barriers, invaders_vs_barriers
from types import SimpleNamespace


def test_module_imports():
    importlib.import_module("game.barriers.barrier")


# Normal tests

def test_player_bullet_damage():
    barrier = Barrier(100, 100)
    before = barrier.mask.count()

    barrier.hit((115, 125), False)

    assert barrier.mask.count() < before
    assert not barrier.is_solid_at((115, 125))


def test_invader_bullet_damage():
    barrier = Barrier(100, 100)
    before = barrier.mask.count()

    barrier.hit((115, 100), True)

    assert barrier.mask.count() < before
    assert not barrier.is_solid_at((115, 102))


def test_barrier_spacing():
    barriers = build_barriers(
        settings.SCREEN_WIDTH, settings.BARRIER_Y
    )

    assert len(barriers) == 4

    positions = [barrier.rect.x for barrier in barriers]

    gaps = [
        positions[i + 1] - positions[i]
        for i in range(len(positions) - 1)
    ]

    assert max(gaps) - min(gaps) <= 1


# Boundary tests

def test_edge_pixel_hit():
    barrier = Barrier(100, 100)

    barrier.hit((100, 100), True)

    assert not barrier.is_solid_at((100, 100))


def test_destroyed_barrier():
    barrier = Barrier(100, 100)

    barrier.erase_overlap(barrier.rect)

    assert barrier.is_destroyed()
    assert not barrier.is_solid_at((115, 115))


# Failure and edge case tests

def test_bullet_passes_through_gap():
    barrier = Barrier(100, 100)
    barriers = pygame.sprite.Group(barrier)

    barrier.erase_overlap(pygame.Rect(110, 100, 10, 32))

    bullet = pygame.sprite.Sprite()
    bullet.rect = pygame.Rect(113, 110, 2, 5)
    bullet.owner = "player"

    bullets = pygame.sprite.Group(bullet)

    bullets_vs_barriers((bullets,), barriers)

    assert bullet in bullets


def test_invader_overlap():
    barrier = Barrier(100, 100)
    barriers = pygame.sprite.Group(barrier)

    invader = pygame.sprite.Sprite()
    invader.rect = pygame.Rect(100, 100, 32, 32)

    fleet = SimpleNamespace(
        invaders=pygame.sprite.Group(invader)
    )

    invaders_vs_barriers(fleet, barriers)

    assert barrier.is_destroyed()
    assert len(barriers) == 0


def test_bullet_collision():
    barrier = Barrier(100, 100)
    barriers = pygame.sprite.Group(barrier)

    bullet = pygame.sprite.Sprite()
    bullet.rect = pygame.Rect(115, 100, 2, 5)
    bullet.owner = "invader"

    bullets = pygame.sprite.Group(bullet)
    before = barrier.mask.count()

    bullets_vs_barriers((bullets,), barriers)

    assert len(bullets) == 0
    assert barrier.mask.count() < before
