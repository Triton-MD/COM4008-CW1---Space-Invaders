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


class Bullet(pygame.sprite.Sprite):
    """Base class for every projectile in the game."""

    def __init__(self, x, y, velocity, owner):
        """Create a bullet centred on x, with its top at y.

        velocity: pixels per second (negative = up, positive = down).
        owner: "player" or "invader".
        """
        # sets up the pygame Sprite part of the object
        super().__init__()
        # A plain white rectangle for the bullet
        self.image = pygame.Surface((settings.BULLET_WIDTH,
                                     settings.BULLET_HEIGHT))
        self.image.fill(settings.WHITE)
        self.rect = self.image.get_rect(midtop=(round(x), round(y)))
        # rect.y is a whole number, so keep the exact position as a float
        self.y = float(self.rect.y)
        # remembers the speed and who fired the projectiles
        self.velocity = velocity
        self.owner = owner

    def update(self, dt):
        """Move by velocity * dt; remove self with kill() once off screen."""
        # moves up or down by speed x time since the last frame
        self.y += self.velocity * dt
        self.rect.y = round(self.y)
        # removes the bullet once it has left the screen
        if self.rect.bottom < 0 or self.rect.top > settings.SCREEN_HEIGHT:
            self.kill()


class PlayerBullet(Bullet):
    """A bullet fired upwards by the player (R2)."""

    def __init__(self, x, y):
        # player bullets move up
        super().__init__(x, y, settings.PLAYER_BULLET_SPEED, "player")


class InvaderBullet(Bullet):
    """A bullet fired downwards by an invader (R1)."""

    def __init__(self, x, y):
        # invader bullets move down
        super().__init__(x, y, settings.INVADER_BULLET_SPEED, "invader")
