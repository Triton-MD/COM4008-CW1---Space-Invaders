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


def resolve(game):
    """Run every collision check for this frame, in the order above.

    Returns the points scored this frame; Game adds them to the score.
    """
    # 1. barriers first, so a bullet stopped by a barrier can't hit anything
    bullets_vs_barriers([game.player_bullets, game.enemy_bullets],
                        game.barriers)
    # 2. player bullets vs invaders, returns the points scored
    points = player_bullets_vs_invaders(game.player_bullets, game.fleet)
    # 3. invader bullets vs player (skipped until there is a player)
    if game.player is not None:
        invader_bullets_vs_player(game.enemy_bullets, game.player)
    # 4. invaders erase any barrier they overlap
    invaders_vs_barriers(game.fleet, game.barriers)
    return points


def bullets_vs_barriers(bullet_groups, barriers):
    """Handle bullet impacts on the barriers."""

    for group in bullet_groups:
        # list() makes a copy, so bullets can be removed while looping
        for bullet in list(group):
            for barrier in barriers:
                overlap = barrier.rect.clip(bullet.rect)

                if overlap.width == 0 or overlap.height == 0:
                    continue

                hit_point = None
                from_above = bullet.owner == "invader"

                rows = range(overlap.top, overlap.bottom)

                # invader bullets search bottom to top, nearest their tip
                if from_above:
                    rows = reversed(rows)

                # finds the first solid pixel, so bullets pass through holes
                for y in rows:
                    for x in range(overlap.left, overlap.right):
                        if barrier.is_solid_at((x, y)):
                            hit_point = (x, y)
                            break

                    if hit_point is not None:
                        break

                if hit_point is not None:
                    # bites the barrier and removes the bullet
                    barrier.hit(hit_point, from_above)
                    bullet.kill()

                    if barrier.is_destroyed():
                        barrier.kill()

                    break


def player_bullets_vs_invaders(player_bullets, fleet):
    """Kill hit invaders, tell the fleet, and return the points scored."""
    points = 0
    # finds every bullet touching an invader; True removes the bullet,
    # False leaves the invader for the fleet to remove
    hits = pygame.sprite.groupcollide(player_bullets, fleet.invaders,
                                      True, False)
    for invaders in hits.values():
        # one bullet only kills one invader, even if it touches two
        for invader in invaders:
            # skips invaders already killed this frame by another bullet
            if invader.alive():
                points += invader.points
                fleet.on_invader_destroyed(invader)
                break
    return points


def invader_bullets_vs_player(enemy_bullets, player):
    """If an invader bullet hits the player, call player.on_hit()."""
    # removes any invader bullets touching the player
    hits = pygame.sprite.spritecollide(player, enemy_bullets, True)
    # only one life is lost, even if two bullets hit in the same frame
    if hits:
        player.on_hit()


def invaders_vs_barriers(fleet, barriers):
    """Remove barrier sections overlapped by invaders."""

    for invader in fleet.invaders:
        for barrier in list(barriers):
            if invader.rect.colliderect(barrier.rect):
                # erases the part of the barrier under the invader
                barrier.erase_overlap(invader.rect)

                # removes the barrier completely once nothing is left
                if barrier.is_destroyed():
                    barrier.kill()
