# Design: R1 Invader fleet

**Owner:** Stefan ·  **Code:** `game/fleet/`  ·  **Tests:** `tests/test_fleet/`

## Requirement
The full invaders array should include the three types of aliens. These should move from side to side, and fire at the player at random. Their speed of movement should increase as the invaders are reduced in number (from being shot).

## Class diagram

Image in docs/diagrams/R1-Fleet-Stefan.png, R1-Fleet-Stefan.mmd

## Algorithm in plain words

Grid Building:
"settings.FLEET_LAYOUT" lists one invader kind for each row, top to bottom.
For each row and each collumn, the fleet creates and invader at a position, this being the starting position which is worked out fromthe column and row spacing. Every invader goes into two different placesL a sprite group to allow for drawing and collisions and a 2d list, that way we know where each invader is. If an invader dies, its grride slot is set to "None".

Moving, reverseing and dropping:
The invaders themselves don't move. The fleet keeps one offset, this being how far the whole block has moved, meaning that each ivaderis drawin at its starting position plus an offset. The offset is a float as the fleet moves less than 1 pixel per frame, this wouldotherwise get rounded to a whole number if int was used instead, possibly causing the fleet movement to look "choppy".

Each frame the fleet finds the left and the right edge, this being the leftmost and rightmost living incader. If the next step would cross the screen margin, it would snap to the edge, flip direction and drop 16 pixels. Using only the living invaders means that the bloxk still reaches the wall even after its outer columns would get destroyed.

Speeding-up:
The fleet speeds up using the formula "speed = 30 x 55 / num of invaders alive", this is capped at 300 pixels per second. The ratio has been chosen due to it staying at a manageable pace foerr the player and would then rush as the number of invaders gets smaller at an exponential rate. A straight-line increase would otherwise feel too fast way too early. The cap is there to keep the invaders fast yet still possible to hit.

Choosing Fleet Shooter:
Only the bottommost alive invader in each column is allowed to shoot, this way the invaders never shoot through each other. A timer has also been included to count down from a random 0.4 - 1.2 seconds, when this timer runs out, a shooter a random would shoot a projectile, UNLESS there are already 3 incader bullets present on the screen which is where the timer would otherwise be paused.

## Interfaces with other requirements

Called by Game (game.py):
Fleet(rng): Bulds a new wave, Game passes random.Random(), tests pass a seeded one
update(dt, enemy_bullets): Move, animate and fire, new bullets go into Game's shared group
alive_count(): Game starts the next wave when this value is at 0
reached_bottom(y): Game ends the game when invaders each the player's row
current_speed(): Should be shown in --debug overlay

Called by collisions.py:
fleet.invaders: The sprite group bullets are checked
on_invader_destroyed(invader): Callback that removes the invader from the grid and the group
incader.points: The points per invader that gets added onto the total score upon invader kill

Used by fleet.py:
InvaderBullet from projectiles.py, a shared bullet base class
assets.image() for incader sprites, falling back to coloured boxes if sprites aren't found by python


## Possible Enhancements

| Enhancement                      | Why                                                            |
|----------------------------------|----------------------------------------------------------------|
| Animation to speed up with fleet | The invaders animation speeds up as they speed up              |
| Cap on invader bullets (3 max)   | Stops the screen from being filled with bullets at the end     |
| Endless waves                    | A new fleet appears once the current one is completely cleared |


## Known limitations

Every wave is the same in difficuly, meaning that it can easily get repetitive
Collisions are achieved using rectablges and not using pixel masts, this means that a bullet can clip a see through corner and it would still count as a hit
Invaders fire at random rather than iming at the player
Only tested at 800 x 600 

## Resources used

Sprites, Groups, Collisions:
https://www.pygame.org/docs/ref/sprite.html : Sprite, Group, groupcollide, spritecolide, kill()
https://www.pygame.org/docs/ref/rect.html : Rect positions are normally whole numbers, this is the reason the fleet keeps a float offset

Game loop and dt:
https://gameprogrammingpatterns.com/game-loop.html : Variable time step and why speed x dt maintains the same movement for the fleet despite hardware used
https://www.pygame.org/docs/ref/time.html : Clocl,tick() returns the milliseconds used to worko out dt

Game states:
https://gameprogrammingpatterns.com/state.html : finite state machines and allowed transitions
https://docs.python.org/3/library/enum.html : the "State" enum

Callbacks (on_invader_destroyed, player.on_hit):
https://gameprogrammingpatterns.com/observer.html : notifies another object instead of changing its incides directly

Seeded Randomness:
https://docs.python.org/3/library/random.html : random,Random(seed) gives the same sequence every run

Testing (conftest.py, fixtures, headless):
https://docs.pytest.org/en/stable/how-to/fixtures.html : the "fleet" fixture and the session fixture in conftest

Assets (assets.py):
https://docs.python.org/3/library/pathlib.html : "Path" and "rglob()" for finding files in the subfolders of the project