"""Heads-up display: draws score, lives and wave number.

Drawing only. The HUD reads values from the Game; it never changes them.
"""

import settings
from game import assets


class HUD:
    """Draws the score, lives and wave number on top of the game."""

    def __init__(self):
        """Load the fonts once (through assets.py)."""
        self.font = assets.font(settings.HUD_FONT, settings.HUD_FONT_SIZE)
        self.big_font = assets.font(settings.HUD_FONT,
                                    settings.HUD_TITLE_SIZE)

    def draw(self, surface, score, lives, wave):
        """Render the score, lives and wave onto the given surface."""
        margin = settings.HUD_MARGIN
        # score written in the top-left corner of the screen
        text = self.font.render(f"SCORE {score}", True, settings.WHITE)
        surface.blit(text, (margin, margin))
        # wave number written in the middle at the top of the screen
        text = self.font.render(f"WAVE {wave}", True, settings.WHITE)
        surface.blit(text, text.get_rect(midtop=(surface.get_width() // 2,
                                                 margin)))
        # lives written in the top-right corner of the screen
        text = self.font.render(f"LIVES {lives}", True, settings.WHITE)
        surface.blit(text, text.get_rect(topright=(surface.get_width()
                                                   - margin, margin)))

    def draw_message(self, surface, title, subtitle=""):
        """Draw a big centred title with an optional line underneath."""
        centre_x = surface.get_width() // 2
        centre_y = surface.get_height() // 2
        text = self.big_font.render(title, True, settings.WHITE)
        surface.blit(text, text.get_rect(center=(centre_x, centre_y - 30)))
        if subtitle:
            text = self.font.render(subtitle, True, settings.WHITE)
            surface.blit(text, text.get_rect(center=(centre_x,
                                                     centre_y + 20)))

    def draw_debug(self, surface, lines):
        """Draw small debug lines in the bottom-left corner."""
        y = surface.get_height() - settings.HUD_MARGIN
        # draws from the bottom up so the last line sits lowest
        for line in reversed(lines):
            text = self.font.render(line, True, settings.GREEN)
            y -= text.get_height()
            surface.blit(text, (settings.HUD_MARGIN, y))
