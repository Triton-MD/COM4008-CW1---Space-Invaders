"""The player's ship: movement, shooting cooldown, lives and respawn (R2).

Read held keys with pygame.key.get_pressed(), not just KEYDOWN events, so
holding fire shoots continuously (gated by a cooldown timer).
"""

import pygame
import settings
from game import assets

class Player(pygame.sprite.Sprite):
    """The player-controlled ship."""

    def __init__(self, lives: int = settings.PLAYER_LIVES, inv_time: float = settings.PLAYER_INV_TIME, sprite_name: str = "player"):
        """TODO: image, rect at the bottom centre, lives, cooldown timer,
        invulnerability timer."""
        super().__init__()
        self.lives = lives
        self.inv_time = inv_time
        self.cd_timer = 0.0
        self.inv_timer = 0.0
        try:
            self.image = assets.image(sprite_name)
        except (NotImplementedError, FileNotFoundError, pygame.error): # fallback to plain surface
            self.image = pygame.Surface((settings.PLAYER_WIDTH, settings.PLAYER_HEIGHT))
            self.image.fill(settings.GREEN)
        self.rect = self.image.get_rect(topleft = (round(settings.PLAYER_START_X),round(settings.PLAYER_START_Y)))
        self.x = float(self.rect.x)

    def update(self, dt, player_bullets) -> None:
        """Move left/right (clamped to the screen) and fire if allowed.

        Hint: rect.clamp_ip(screen_rect) keeps the ship on screen.
        """
        pass

    def can_fire(self) -> bool:
        """Return True if the shot cooldown has finished (and under bullet cap)."""
        raise NotImplementedError

    def on_hit(self) -> None:
        """Callback from collisions.py: lose a life unless invulnerable.

        Edge case to test: a second hit during invulnerability does nothing.
        """
        if self.inv_timer > 0:
            return
        self.lives -= 1
        if not self.is_dead():
            self.respawn()

    def respawn(self) -> None:
        """Return to the centre with a short invulnerability window."""
        self.rect.topleft = (round(settings.PLAYER_START_X),round(settings.PLAYER_START_Y))
        self.inv_timer = self.inv_time

    def is_dead(self) -> bool:
        """Return True when lives have run out."""
        if self.lives <= 0:
            return True
        return False
