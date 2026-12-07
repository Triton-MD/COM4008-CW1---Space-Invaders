# Space Invaders: technical documentation

In-repo reference for anyone working on the code. Design reasoning, testing
evidence and the dev log live on the GitHub wiki (drafts in `wiki/`); this file
explains how the code fits together.

## 1. Overview

<!-- A python/pygame based shooter where the player is a ship along the bottom of the screen,
shooting a fleet of 55 invaders with the option to use 4 different barriers as cover which wear
away over time as the invaders shoot them while attempting to shoot the player. -->

## 2. Getting started

- Requirements: Python 3.12, see `requirements.txt`
- Run: `python main.py` from the project root
- Test: `pytest`

## 3. Architecture

### Main loop

Each frame does handle_events, then update(dt) (allowing the fleet, the player and the bullets to move),
then collisions.resolve(game) returns points. dt makes sure that the game's pace stays the same despite hardware
differences.
handle_events -> update(dt) -> collisions.resolve -> draw

### Game states

MENU, PLAYING, RESPAWNING, GAME_OVER and the transitions.

## 4. Modules

| Module                | Owner  | Responsibility                |
|-----------------------|--------|-------------------------------|
| `game/game.py`        | Shared | Main loop, owns sprite groups |
| `game/states.py`      | Shared | State machine                 |
| `game/projectiles.py` | Shared | Bullet classes                |
| `game/collisions.py`  | Shared | Collision step                |
| `game/hud.py`         | Shared | Score, lives, wave            |
| `game/assets.py`      | Shared | Loads images, sounds, fonts   |
| `game/fleet/`         | Stefan | Invaders and fleet            |
| `game/player/`        | Sasha  | Player ship                   |
| `game/barriers/`      | Yousaf | Barriers                      |

## 5. Assets

Naming convention (lowercase_with_underscores_frame.png), where each kind
of asset lives.

## 6. Testing

Each part has its own designated fule in the tests folder where pygame runs without the use of a window.

## 7. Known issues and limitations
 No high score sagings, game only tested on 800x600
