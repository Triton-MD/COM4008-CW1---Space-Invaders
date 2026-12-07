"""Bullets: the shared Bullet base class, PlayerBullet and InvaderBullet.

SHARED FILE: R1 and R2 both subclass Bullet, so agree this interface in
week 1 and change it only through a reviewed PR.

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

    def __init__(self, x:float, y:float, velocity:int, owner:str, sprite_name:str = "bullet"):
        """Create a bullet at (x, y) moving at velocity px/s, fired by owner.

        TODO: call super().__init__(), build self.image and self.rect,
        store velocity and owner.
        """
        super().__init__()
        try:
            self.image = assets.image(sprite_name)
        except (NotImplementedError, FileNotFoundError, pygame.error): # fallback to plain surface
            self.image = pygame.Surface((settings.BULLET_WIDTH, settings.BULLET_HEIGHT))
            self.image.fill(settings.WHITE)
        self.rect = self.image.get_rect(center=(round(x), round(y)))
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)
        self.velocity = velocity
        self.owner = owner

    def update(self, dt:float) -> None:
        """Move by velocity * dt; remove self with kill() once off screen."""
        self.y = self.y+(self.velocity * dt)
        self.rect.y = round(self.y)
        if self.rect.bottom < 0 or self.rect.top > settings.SCREEN_HEIGHT:
            self.kill()



class PlayerBullet(Bullet):
    """A bullet fired upwards by the player (R2)."""
    def __init__(self, x: float, y: float):
        super().__init__(x, y, settings.PLAYER_BULLET_SPEED, "player")



class InvaderBullet(Bullet):
    """A bullet fired downwards by an invader (R1)."""
    def __init__(self, x: float, y: float):
        super().__init__(x, y, settings.INVADER_BULLET_SPEED, "invader")
