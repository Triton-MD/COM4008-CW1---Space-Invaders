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


def resolve(game):
    """Run every collision check for this frame, in the order above.

    TODO: call the helper functions below in order. Return or apply the
    score gained this frame.
    """
    pass



def bullets_vs_barriers(bullet_groups, barriers):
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



def player_bullets_vs_invaders(player_bullets, fleet):
    """Kill hit invaders, tell the fleet, and return the points scored."""
    pass

def invader_bullets_vs_player(enemy_bullets, player):
    """If an invader bullet hits the player, call player.on_hit()."""
    pass

def invaders_vs_barriers(fleet, barriers):
    """Remove barrier sections overlapped by invaders."""

    for invader in fleet.invaders:
        for barrier in list(barriers):
            if invader.rect.colliderect(barrier.rect):
                barrier.erase_overlap(invader.rect)

                if barrier.is_destroyed():
                    barrier.kill()



