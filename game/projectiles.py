"""Bullets: the shared Bullet base class, PlayerBullet and InvaderBullet.

SHARED FILE: R1 and R2 both subclass Bullet

Agreed interface:
- rect       position and size (from pygame.sprite.Sprite)
- velocity   pixels per second (negative = up)
- owner      "player" or "invader"
- update(dt) move by velocity * dt, and kill() when off screen so the
             sprite group never grows forever
"""

import pygame

import settings
from game import assets


class Bullet(pygame.sprite.Sprite):
    """Base class for every projectile in the game."""

    def __init__(self, x: float, y: float, velocity: int, owner: str,
                 sprite_name: str = "bullet"):
        """Create a bullet at (x, y) moving at velocity px/s, fired by owner.

        velocity: pixels per second (negative = up, positive = down).
        owner: "player" or "invader".
        """
        # sets up the pygame Sprite part of the object
        super().__init__()
        # use the bullet sprite, or a plain white rectangle if it's missing
        try:
            self.image = assets.image(sprite_name)
        except (NotImplementedError, FileNotFoundError, pygame.error):
            self.image = pygame.Surface((settings.BULLET_WIDTH,
                                         settings.BULLET_HEIGHT))
            self.image.fill(settings.WHITE)
        self.rect = self.image.get_rect(center=(round(x), round(y)))
        # rect.y is a whole number, so keep the exact position as a float
        self.y = float(self.rect.y)
        # remembers the speed and who fired the projectile
        self.velocity = velocity
        self.owner = owner

    def update(self, dt: float) -> None:
        """Move by velocity * dt; remove self with kill() once off screen."""
        # moves up or down by speed x time since the last frame
        self.y += self.velocity * dt
        self.rect.y = round(self.y)
        # removes the bullet once it has left the screen
        if self.rect.bottom < 0 or self.rect.top > settings.SCREEN_HEIGHT:
            self.kill()


class PlayerBullet(Bullet):
    """A bullet fired upwards by the player (R2)."""

    def __init__(self, x: float, y: float):
        # player bullets move up
        super().__init__(x, y, settings.PLAYER_BULLET_SPEED, "player")


class InvaderBullet(Bullet):
    """A bullet fired downwards by an invader (R1)."""

    def __init__(self, x: float, y: float):
        # invader bullets move down
        super().__init__(x, y, settings.INVADER_BULLET_SPEED, "invader")
