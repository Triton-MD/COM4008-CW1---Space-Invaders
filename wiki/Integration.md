# Integration

## Shared interfaces

| Interface | Where | Used by | What it does |
|-----------|-------|---------|--------------|
| `Bullet` base class | `game/projectiles.py` | R1, R2 | `rect`, `velocity`, `owner` ("player" / "invader"), `update(dt)` moves the bullet and removes it off screen |
| `PlayerBullet` / `InvaderBullet` | `game/projectiles.py` | R2 / R1 | Bullets with the right speed and owner |
| Shared sprite groups | `game/game.py` | All | `Game` owns `player_bullets`, `enemy_bullets` and `barriers`; each part adds to them instead of keeping its own |
| `fleet.on_invader_destroyed(invader)` | `game/fleet/fleet.py` | collisions.py | Removes a dead invader from the fleet's grid and group |
| `player.on_hit()` | `game/player/player.py` | collisions.py | Loses a life (unless invulnerable) and respawns |
| `barrier.hit()`, `is_solid_at()`, `erase_overlap()`, `is_destroyed()` | `game/barriers/barrier.py` | collisions.py | Lets bullets and invaders wear barriers away |
| `assets.image(name)` | `game/assets.py` | All | Loads a sprite by name; every part falls back to a coloured box if the image is missing |
| `settings.py` | project root | All | Every number (sizes, speeds, counts) lives here, so nothing is hard-coded |

Callbacks, not reach-ins: `collisions.py` never edits the fleet, player or
barriers directly. It calls their methods, so each owner stays in control of
their own code.

Result after integration: all 62 tests pass (fleet, player, barriers,
collisions, states, HUD and full-game tests), and the game runs with the real
player, four eroding barriers and the invader sprites.
