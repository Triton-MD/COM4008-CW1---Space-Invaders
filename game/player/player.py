"""The player's ship: movement, shooting cooldown, lives and respawn (R2).

Read held keys with pygame.key.get_pressed(), not just KEYDOWN events, so
holding fire shoots continuously (gated by a cooldown timer).
"""

import pygame
import settings
from game import assets
from game import projectiles

class Player(pygame.sprite.Sprite):
    """The player-controlled ship."""

    def __init__(self, lives: int = settings.PLAYER_LIVES, inv_time: float = settings.PLAYER_INV_TIME, shot_cd:float =settings.PLAYER_SHOT_CD , sprite_name: str = "player"):
        """TODO: image, rect at the bottom centre, lives, cooldown timer,
        invulnerability timer."""
        super().__init__()
        self.lives = lives
        self.inv_time = inv_time
        self.cd = shot_cd
        self.cd_timer = 0.0
        self.inv_timer = 0.0
        try:
            self.image = assets.image(sprite_name)
        except (NotImplementedError, FileNotFoundError, pygame.error): # fallback to plain surface
            self.image = pygame.Surface((settings.PLAYER_WIDTH, settings.PLAYER_HEIGHT))
            self.image.fill(settings.GREEN)
        self.rect = self.image.get_rect(topleft = (round(settings.PLAYER_START_X),round(settings.PLAYER_START_Y)))
        self.x = float(self.rect.x)

    def update(self, dt:float, player_bullets) -> None:
        """Move left/right (clamped to the screen) and fire if allowed.

        Hint: rect.clamp_ip(screen_rect) keeps the ship on screen.
        """
        self.cd_timer = max(0.0, self.cd_timer - dt)
        self.inv_timer = max(0.0, self.inv_timer - dt)
        keys = pygame.key.get_pressed()
        left:bool = keys[pygame.K_LEFT] or keys[pygame.K_a]
        right:bool = keys[pygame.K_RIGHT] or keys[pygame.K_d]
        if not (left and right): # check if both keys are pressed, otherwise move
            if left:
                self.x -= settings.PLAYER_SPEED * dt
            if right:
                self.x += settings.PLAYER_SPEED * dt
            self.rect.x = round(self.x)
            self.rect.clamp_ip(pygame.Rect(0, 0, settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))
            self.x = float(self.rect.x)

        if keys[pygame.K_SPACE] and self.can_fire(): # shooting check
            player_bullets.add(projectiles.PlayerBullet(self.rect.centerx, self.rect.top))
            self.cd_timer = self.cd

    def can_fire(self) -> bool:
        """Return True if the shot cooldown has finished (and under bullet cap)."""
        if self.cd_timer <=0:
            return True
        return False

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
        self.x = float(self.rect.x)
        self.inv_timer = self.inv_time

    def is_dead(self) -> bool:
        """Return True when lives have run out."""
        if self.lives <= 0:
            return True
        return False
