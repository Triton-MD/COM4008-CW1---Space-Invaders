"""The one collision step, run once per frame in a fixed order.

SHARED FILE: Write the order on the integration wiki page and explain why.

Order:
1. Bullets vs barriers    (first, so barriers actually protect)
2. Player bullets vs invaders
3. Invader bullets vs player
4. Invaders vs barriers   (descending invaders erase what they overlap)

Callbacks, not reach-ins: this module calls fleet.on_invader_destroyed(invader)
and player.on_hit(); it does not edit their internals directly.
"""
import pygame
from game.fleet.fleet import Fleet
from game.fleet.invader import Invader
from game.player.player import Player

def resolve(game) ->int:
    """Run every collision check for this frame, in the order above.

    Call the helper functions below in order and return the score gained this frame.
    """
    bullets_vs_barriers((game.player_bullets, game.enemy_bullets), game.barriers) # call this first to utilise the barriers and block bullets
    score = player_bullets_vs_invaders(game.player_bullets, game.fleet)
    invader_bullets_vs_player(game.enemy_bullets, game.player)
    invaders_vs_barriers(game.fleet, game.barriers)
    
    return score


def bullets_vs_barriers(bullet_groups, barriers) -> None:
    """Handle bullet impacts on the barriers."""

    for group in bullet_groups:
        for bullet in list(group):
            for barrier in barriers:
                overlap = barrier.rect.clip(bullet.rect)

                if overlap.width == 0 or overlap.height == 0:
                    continue

                hit_point = None
                from_above = bullet.owner == "invader"

                rows = range(overlap.top, overlap.bottom)

                if from_above:
                    rows = reversed(rows)

                for y in rows:
                    for x in range(overlap.left, overlap.right):
                        if barrier.is_solid_at((x, y)):
                            hit_point = (x, y)
                            break

                    if hit_point is not None:
                        break

                if hit_point is not None:
                    barrier.hit(hit_point, from_above)
                    bullet.kill()

                    if barrier.is_destroyed():
                        barrier.kill()

                    break


def player_bullets_vs_invaders(player_bullets: pygame.sprite.Group, fleet: Fleet) -> int:
    """Kill hit invaders, tell the fleet, and return the points scored."""
    
    hits = pygame.sprite.groupcollide(fleet.invaders, player_bullets, False, True) # sprite.groupcollide(group1, group2, dokill1, dokill2)
    score = 0
    for invader in hits:
        if isinstance(invader, Invader):
            score += invader.points
            fleet.on_invader_destroyed(invader)
    return score


def invader_bullets_vs_player(enemy_bullets: pygame.sprite.Group, player: Player) -> None:
    """If an invader bullet hits the player, call player.on_hit()."""
    
    if pygame.sprite.spritecollide(player, enemy_bullets, True): # spritecollide(sprite, group, dokill) - dokill applies to group
        player.on_hit()


def invaders_vs_barriers(fleet, barriers) -> None:
    """Remove barrier sections overlapped by invaders."""

    for invader in fleet.invaders:
        for barrier in list(barriers):
            if invader.rect.colliderect(barrier.rect):
                barrier.erase_overlap(invader.rect)

                if barrier.is_destroyed():
                    barrier.kill()



