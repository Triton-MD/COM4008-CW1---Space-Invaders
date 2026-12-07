"""Tests for the shared collision step: game/collisions.py.

Organise tests as normal, boundary and failure/edge cases. Each test name
should appear in the wiki's requirements traceability table.
"""

import importlib
import pygame
from game.fleet.fleet import Fleet
from game.player.player import Player
from game.barriers.barrier import Barrier
from game import projectiles
from game import collisions
import settings
from types import SimpleNamespace

def test_module_imports():
    """Placeholder so the suite runs from day one; keep it as a smoke test."""
    importlib.import_module("game.collisions")


def test_invader_bullet_hitting_player_damages_player() -> None:
    """Normal: an invader bullet hitting the player removes the bullet and deducts a life."""
    player = Player(lives=3)
    bullet = projectiles.InvaderBullet(player.rect.centerx, player.rect.centery)
    enemy_bullets = pygame.sprite.Group(bullet)

    collisions.invader_bullets_vs_player(enemy_bullets, player)

    assert len(enemy_bullets) == 0
    assert player.lives == 2


def test_bullet_hitting_invader_removes_both_and_adds_score() -> None:
    """Normal: a bullet hitting an invader destroys both and awards points."""
    fleet = Fleet()
    target = fleet.grid[4][5]
    assert target is not None

    bullet = projectiles.PlayerBullet(target.rect.centerx, target.rect.centery)
    player_bullets = pygame.sprite.Group(bullet)

    score = collisions.player_bullets_vs_invaders(player_bullets, fleet)

    assert score == settings.INVADER_POINTS[target.kind]
    assert len(player_bullets) == 0
    assert target not in fleet.invaders
    assert fleet.grid[4][5] is None


def test_barriers_block_bullets_before_invaders() -> None:
    """Normal: bullets vs barriers runs before bullets vs invaders."""
    fleet = Fleet()
    target = fleet.grid[4][5]
    assert target is not None

    # Place a barrier overlapping the exact same spot as the target invader
    barrier = Barrier(target.rect.x, target.rect.y)
    bullet = projectiles.PlayerBullet(target.rect.centerx, target.rect.centery)

    # SimpleNamespace builds a lightweight mock Game object with dot-access attributes
    # (e.g. game.fleet) so resolve() can be unit-tested without opening a Pygame window.
    game = SimpleNamespace(
        player_bullets=pygame.sprite.Group(bullet),
        enemy_bullets=pygame.sprite.Group(),
        barriers=pygame.sprite.Group(barrier),
        fleet=fleet,
        player=Player(),
    )
    score = collisions.resolve(game)

    assert score == 0  # no points awarded
    assert len(game.player_bullets) == 0  # bullet was absorbed by the barrier
    assert target in fleet.invaders  # invader survived unharmed
    assert fleet.grid[4][5] is target


def test_bullet_clipping_invader_corner() -> None:
    """Boundary: a bullet overlapping an invader by 1 pixel on the corner still counts as a hit."""
    fleet = Fleet()
    target = fleet.grid[4][5]
    assert target is not None

    bullet = projectiles.PlayerBullet(0, 0)
    # Position bullet so only its top-left pixel touches the invader's bottom-right pixel
    bullet.rect.topleft = (target.rect.right - 1, target.rect.bottom - 1)
    player_bullets = pygame.sprite.Group(bullet)

    score = collisions.player_bullets_vs_invaders(player_bullets, fleet)

    assert score == settings.INVADER_POINTS[target.kind]
    assert len(player_bullets) == 0
    assert fleet.grid[4][5] is None


def test_two_bullets_hitting_same_invader_score_once():
    """Failure/edge: two bullets hitting one invader on the same frame award points only once."""
    fleet = Fleet()
    target = fleet.grid[4][5]
    assert target is not None

    bullet_1 = projectiles.PlayerBullet(target.rect.centerx - 1, target.rect.centery)
    bullet_2 = projectiles.PlayerBullet(target.rect.centerx + 1, target.rect.centery)
    player_bullets = pygame.sprite.Group(bullet_1, bullet_2)

    score = collisions.player_bullets_vs_invaders(player_bullets, fleet)

    assert score == settings.INVADER_POINTS[target.kind]  # scored once, not twice
    assert len(player_bullets) == 0                       # both bullets removed
    assert fleet.grid[4][5] is None

# TODO normal:   a bullet hitting an invader removes both and adds score
# TODO normal:   bullets vs barriers is checked before bullets vs invaders
# TODO boundary: a bullet clipping the corner of an invader
# TODO failure:  two bullets hitting the same invader in one frame score once
