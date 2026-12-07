"""Tests for the shared collision step: game/collisions.py.

Organise tests as normal, boundary and failure/edge cases. Each test name
should appear in the wiki's requirements traceability table.
"""

import importlib
import random
from types import SimpleNamespace

import pygame

from game import collisions
from game.fleet.fleet import Fleet
from game.projectiles import InvaderBullet, PlayerBullet


def test_module_imports():
    """Placeholder so the suite runs from day one; keep it as a smoke test."""
    importlib.import_module("game.collisions")


def test_resolve_returns_zero_with_no_hits():
    # empty groups, a real fleet and no player: nothing to hit
    game = SimpleNamespace(
        player_bullets=pygame.sprite.Group(),
        enemy_bullets=pygame.sprite.Group(),
        barriers=pygame.sprite.Group(),
        fleet=Fleet(rng=random.Random(1)),
        player=None,
    )
    assert collisions.resolve(game) == 0


# --- Helpers for the tests below ---

class FakeBarrier(pygame.sprite.Sprite):
    """Stands in for R3's Barrier: solid everywhere, counts hits."""

    def __init__(self, rect):
        super().__init__()
        self.rect = pygame.Rect(rect)
        self.hits = 0
        self.erased = 0

    def is_solid_at(self, point):
        return True

    def hit(self, point, from_above):
        self.hits += 1

    def erase_overlap(self, rect):
        self.erased += 1

    def is_destroyed(self):
        return False


class FakePlayer(pygame.sprite.Sprite):
    """Stands in for R2's Player: counts how often it is hit."""

    def __init__(self, rect):
        super().__init__()
        self.rect = pygame.Rect(rect)
        self.hits = 0

    def on_hit(self):
        self.hits += 1


def make_game():
    """A tiny stand-in game with a real fleet and empty groups."""
    return SimpleNamespace(
        player_bullets=pygame.sprite.Group(),
        enemy_bullets=pygame.sprite.Group(),
        barriers=pygame.sprite.Group(),
        fleet=Fleet(rng=random.Random(1)),
        player=None,
    )


def bullet_on(rect):
    """A player bullet sitting at the centre of a rect."""
    bullet = PlayerBullet(rect.centerx, rect.centery)
    bullet.rect.center = rect.center
    return bullet


# Normal

def test_bullet_hitting_invader_removes_both_and_scores():
    # a bullet on the top-left invader should kill it and score its points
    game = make_game()
    invader = game.fleet.grid[0][0]
    game.player_bullets.add(bullet_on(invader.rect))
    points = collisions.resolve(game)
    assert points == invader.points
    assert not invader.alive()
    assert len(game.player_bullets) == 0
    assert game.fleet.grid[0][0] is None


def test_one_bullet_touching_two_invaders_kills_one():
    # one bullet touching two invaders should still only kill one
    game = make_game()
    top, below = game.fleet.grid[0][0], game.fleet.grid[1][0]
    # a tall bullet that spans both invaders
    bullet = bullet_on(top.rect)
    bullet.rect.height = below.rect.bottom - top.rect.top
    bullet.rect.top = top.rect.top
    game.player_bullets.add(bullet)
    collisions.resolve(game)
    assert game.fleet.alive_count() == game.fleet.start_total - 1


def test_barrier_is_checked_before_invaders():
    # a barrier in front of an invader should stop the bullet first
    game = make_game()
    invader = game.fleet.grid[4][0]
    game.barriers.add(FakeBarrier(invader.rect))  # barrier in the way
    game.player_bullets.add(bullet_on(invader.rect))
    assert collisions.resolve(game) == 0
    assert invader.alive()
    assert game.barriers.sprites()[0].hits == 1


def test_invader_bullet_hits_player():
    # an invader bullet on the player costs a life and is removed
    game = make_game()
    game.player = FakePlayer((300, 500, 40, 20))
    bullet = InvaderBullet(320, 500)
    bullet.rect.center = game.player.rect.center
    game.enemy_bullets.add(bullet)
    collisions.resolve(game)
    assert game.player.hits == 1
    assert len(game.enemy_bullets) == 0


def test_invader_overlapping_barrier_erases_it():
    # an invader sitting on a barrier should erase part of it
    game = make_game()
    invader = game.fleet.grid[4][0]
    barrier = FakeBarrier(invader.rect)
    game.barriers.add(barrier)
    collisions.resolve(game)
    assert barrier.erased == 1


# Boundary

def test_bullet_clipping_invader_corner_still_hits():
    # only 1 px of overlap should still count as a hit
    game = make_game()
    invader = game.fleet.grid[0][0]
    bullet = bullet_on(invader.rect)
    bullet.rect.bottomleft = (invader.rect.right - 1, invader.rect.top + 1)
    game.player_bullets.add(bullet)
    assert collisions.resolve(game) == invader.points


# Failure / edge

def test_two_bullets_on_one_invader_score_once():
    # two bullets on the same invader should only score once
    game = make_game()
    invader = game.fleet.grid[0][0]
    game.player_bullets.add(bullet_on(invader.rect), bullet_on(invader.rect))
    assert collisions.resolve(game) == invader.points


def test_two_bullets_on_player_lose_one_life():
    # two bullets hitting together should only cost one life
    game = make_game()
    game.player = FakePlayer((300, 500, 40, 20))
    for _ in range(2):
        bullet = InvaderBullet(320, 500)
        bullet.rect.center = game.player.rect.center
        game.enemy_bullets.add(bullet)
    collisions.resolve(game)
    assert game.player.hits == 1
