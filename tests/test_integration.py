"""Integration tests: build a small game world and step it a few frames.

Organise tests as normal, boundary and failure/edge cases. Each test name
should appear in the wiki's requirements traceability table.
"""

import importlib

import pygame
import pytest

import settings
from game.states import State


def test_module_imports():
    """Placeholder so the suite runs from day one; keep it as a smoke test."""
    importlib.import_module("game.game")


# TODO: bullet travels, hits, invader count drops, fleet speed rises
# TODO: invader bullet hits player -> life lost -> respawn state
# TODO: invaders reaching the player row -> game over


def test_game_steps_fleet_and_fires():
    # build the real game and run 5 seconds of frames
    from game.game import Game
    game = Game()
    game.start_game()  # leave the menu
    start_x = game.fleet.grid[0][0].rect.x
    fired = False
    for _ in range(300):
        game.update(1 / 60)
        fired = fired or len(game.enemy_bullets) > 0
    assert game.fleet.grid[0][0].rect.x != start_x   # fleet moved
    assert fired                                     # invaders shot


def test_game_over_when_invaders_land():
    from game.game import Game
    from game.states import State
    # build a fresh game
    game = Game()
    game.start_game()  # leave the menu
    # push the fleet down to the landing line
    game.fleet.offset_y = 1000
    for inv in game.fleet.invaders:
        inv.place(game.fleet.offset_x, game.fleet.offset_y)
    game.update(1 / 60)
    # landing should end the game
    assert game.state == State.GAME_OVER


def test_next_wave_when_fleet_cleared():
    from game.game import Game
    # build a fresh game
    game = Game()
    game.start_game()  # leave the menu
    # destroy every invader
    for inv in list(game.fleet.invaders):
        game.fleet.on_invader_destroyed(inv)
    # one frame should start wave 2 with a full fleet
    game.update(1 / 60)
    assert game.wave == 2
    assert game.fleet.alive_count() == 55


class FakePlayer(pygame.sprite.Sprite):
    """Stands in for R2's Player until it is merged (same interface)."""

    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((32, 32))
        self.rect = self.image.get_rect(midbottom=(400, 590))
        self.lives = 3
        self.respawned = False

    def update(self, dt, player_bullets):
        pass

    def on_hit(self):
        self.lives -= 1

    def respawn(self):
        self.respawned = True

    def is_dead(self):
        return self.lives <= 0


def make_game_with_player():
    # Build a game, swap in the fake player and start playing
    from game.game import Game
    game = Game()
    game.start_game()
    game.player = FakePlayer()
    game.last_lives = game.lives()
    return game


def test_game_starts_on_menu_and_enter_starts():
    from game.game import Game
    game = Game()
    assert game.state == State.MENU
    game.handle_key(pygame.K_RETURN)
    assert game.state == State.PLAYING


def test_pause_stops_the_fleet():
    game = make_game_with_player()
    game.handle_key(pygame.K_p)
    assert game.state == State.PAUSED
    # Nothing moves while paused
    x = game.fleet.grid[0][0].rect.x
    game.update(1.0)
    assert game.fleet.grid[0][0].rect.x == x
    game.handle_key(pygame.K_p)
    assert game.state == State.PLAYING


def test_losing_a_life_respawns_after_delay():
    game = make_game_with_player()
    game.player.on_hit()
    game.update(1 / 60)
    assert game.state == State.RESPAWNING
    assert len(game.enemy_bullets) == 0
    # After the delay the player comes back and play carries on
    game.update(settings.RESPAWN_DELAY + 0.1)
    assert game.player.respawned
    assert game.state == State.PLAYING


def test_last_life_lost_is_game_over():
    game = make_game_with_player()
    game.player.lives = 1
    game.last_lives = 1
    game.player.on_hit()
    game.update(1 / 60)
    assert game.state == State.GAME_OVER


def test_invalid_state_change_is_refused():
    from game.game import Game
    game = Game()
    with pytest.raises(ValueError):
        game.change_state(State.GAME_OVER)   # MENU -> GAME_OVER not allowed


def test_draw_every_state_without_crashing():
    game = make_game_with_player()
    game.debug = True
    for state in (State.PLAYING, State.PAUSED, State.GAME_OVER, State.MENU):
        game.state = state
        game.draw()
