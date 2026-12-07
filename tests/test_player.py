"""Tests for R2: game/player/ (Player).

Organise tests as normal, boundary and failure/edge cases. Each test name
should appear in the wiki's requirements traceability table.
"""

import importlib
import pygame
import settings
from game.player.player import Player
from game.projectiles import PlayerBullet


def test_module_imports():
    """Placeholder so the suite runs from day one; keep it as a smoke test."""
    importlib.import_module("game.player.player")


def test_player_initial_state() -> None:
    """Tests if the Player object is initialised correctly."""
    player = Player()
    assert player.lives == settings.PLAYER_LIVES
    assert player.can_fire() is True
    assert player.is_dead() is False
    assert player.rect.topleft == (round(settings.PLAYER_START_X),round(settings.PLAYER_START_Y))


def test_player_loses_life_and_respawns_on_hit() -> None:
    """Normal: a hit player loses one life, recenters, and becomes invulnerable."""
    player = Player()
    spawn_x = player.rect.x #store default spawn
    player.rect.x = 0 if spawn_x != 0 else 50 # move the player to a location that is different from the spawnpoint
    player.x = float(player.rect.x)

    player.on_hit()

    assert player.lives == settings.PLAYER_LIVES - 1
    assert player.rect.topleft == (round(settings.PLAYER_START_X), round(settings.PLAYER_START_Y))
    assert player.inv_timer > 0


def _emulate_key_press(pressed_keys: list[int]) -> dict[int, bool]:
    """Return a key-state lookup where only the given key codes are True."""
    keys = {
        pygame.K_LEFT: False,
        pygame.K_RIGHT: False,
        pygame.K_a: False,
        pygame.K_d: False,
        pygame.K_SPACE: False,
    }
    for k in pressed_keys:
        keys[k] = True
    return keys

def test_holding_fire_for_1_sec_gives_expected_shots(monkeypatch) -> None:
    """Normal: holding fire for 1 s fires the expected cooldown-gated number of bullets."""
    monkeypatch.setattr(pygame.key, "get_pressed", lambda:_emulate_key_press([pygame.K_SPACE]))
    player = Player()
    bullets = pygame.sprite.Group()

    for _ in range(20):
        player.update(0.05, bullets)

    expected_shots = int(1.0 // settings.PLAYER_SHOT_CD)
    assert len(bullets) == expected_shots


def test_fire_pressed_exactly_at_cooldown_end(monkeypatch) -> None:
    """Boundary: firing is blocked just before cooldown ends, and allowed right at cooldown end."""
    monkeypatch.setattr(pygame.key, "get_pressed", lambda:_emulate_key_press([pygame.K_SPACE]))
    player = Player(shot_cd=0.5)
    bullets = pygame.sprite.Group()

    # Fires immediately on first frame
    player.update(0.0, bullets)
    assert len(bullets) == 1
    assert player.can_fire() is False

    # Still blocked just before cooldown finishes (0.25s elapsed out of 0.5s)
    player.update(0.25, bullets)
    assert len(bullets) == 1
    assert player.can_fire() is False

    # Fires again right when the remaining 0.25s elapses (hits 0.0 exactly)
    player.update(0.25, bullets)
    assert len(bullets) == 2
    assert player.can_fire() is False


def test_losing_last_life_sets_is_dead() -> None:
    """Boundary: losing the final life marks the player as dead.
    TODO also check if game over
    """
    player = Player(lives=1)
    assert player.is_dead() is False

    player.on_hit()

    assert player.lives == 0
    assert player.is_dead() is True


def test_offscreen_bullets_are_removed() -> None:
    """Failure/edge: bullets leaving the screen call kill() so group size stays bounded."""
    bullets = pygame.sprite.Group()
    bullet = PlayerBullet(round(settings.PLAYER_START_X), 20)
    bullets.add(bullet)

    for _ in range(20):
        bullets.update(0.05)

    assert len(bullets) == 0


def test_2nd_hit_during_invulnerability_does_nothing() -> None:
    """Failure/edge: a second hit while invulnerable is ignored."""
    player = Player()
    player.on_hit()
    lives_after_first_hit = player.lives

    player.on_hit()

    assert player.lives == lives_after_first_hit


def test_player_movement_clamped_to_screen_edges(monkeypatch) -> None:
    """Boundary: player cannot move past the left or right screen edges."""
    player = Player()
    bullets = pygame.sprite.Group()

    # Hold left long enough to hit the left wall
    monkeypatch.setattr(pygame.key, "get_pressed", lambda: _emulate_key_press([pygame.K_LEFT]))
    player.update(10.0, bullets)
    assert player.rect.left == 0

    # Hold right long enough to hit the right wall
    monkeypatch.setattr(pygame.key, "get_pressed", lambda: _emulate_key_press([pygame.K_RIGHT]))
    player.update(10.0, bullets)
    assert player.rect.right == settings.SCREEN_WIDTH
