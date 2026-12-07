"""Tests for the HUD and the shared asset loaders."""

import pygame
import pytest

from game import assets
from game.hud import HUD


def test_hud_draws_text_onto_surface():
    surface = pygame.Surface((800, 600))
    HUD().draw(surface, score=120, lives=2, wave=3)
    # something other than black was drawn in the top-left corner
    corner = pygame.Rect(0, 0, 200, 40)
    assert any(surface.get_at((x, y)) != (0, 0, 0, 255)
               for x in range(corner.width) for y in range(corner.height))


def test_font_is_cached():
    assert assets.font(None, 20) is assets.font(None, 20)


def test_missing_font_falls_back_to_default():
    assert assets.font("no_such_font", 20) is not None


def test_missing_sound_raises():
    with pytest.raises(FileNotFoundError):
        assets.sound("no_such_sound")
