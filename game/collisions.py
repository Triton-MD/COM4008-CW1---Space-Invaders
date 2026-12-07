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

    Returns the points scored this frame; Game adds them to the score.
    """
    # 1. barriers first, this way bullet stopped by a barrier can't hit anything else
    bullets_vs_barriers([game.player_bullets, game.enemy_bullets],
                        game.barriers)
    # 2. player bullets vs invaders ("or 0" while R2's version is a stub)
    points = player_bullets_vs_invaders(game.player_bullets, game.fleet) or 0
    # 3. invader bullets vs player (skipped until there is a player)
    if game.player is not None:
        invader_bullets_vs_player(game.enemy_bullets, game.player)
    # 4. invaders erase any barrier they overlap
    invaders_vs_barriers(game.fleet, game.barriers)
    return points


def bullets_vs_barriers(bullet_groups, barriers):
    """Remove bullets that hit a barrier and erode the barrier at that point."""
    pass


def player_bullets_vs_invaders(player_bullets, fleet):
    """Kill hit invaders, tell the fleet, and return the points scored."""
    pass


def invader_bullets_vs_player(enemy_bullets, player):
    """If an invader bullet hits the player, call player.on_hit()."""
    pass


def invaders_vs_barriers(fleet, barriers):
    """Erase the parts of barriers that invaders overlap."""
    pass
