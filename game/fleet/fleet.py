"""The invader fleet: the 2D grid, movement, edge bounce, speed-up and firing (R1).

The fleet keeps two views of the same invaders:
- self.invaders: a pygame.sprite.Group, for drawing and collisions
- self.grid[row][col]: a 2D list (None where an invader died), for column
  logic such as "which invader is at the bottom of column 3?". The grid is
  "the full invaders array" the requirement asks for.

The fleet moves, not the invaders: each invader has a fixed home position and
the fleet keeps one float offset. rect.x is an int, so moving rects directly
by less than 1 px per frame would round to 0 and the fleet would never move.

Game rules (current_speed, shooters, living_bounds...) need no window, so the
tests call them directly.
"""

import random

import pygame

import settings
from game.fleet.invader import Invader
from game.projectiles import InvaderBullet


class Fleet:
    """All the invaders, moving and firing as one unit."""

    def __init__(self, rng: random.Random | None = None):
        """Build the grid from settings.FLEET_LAYOUT.

        rng: a random.Random object. Tests pass random.Random(seed) so firing
        is the same on every run; the game passes random.Random().
        """
        # uses the given random generator, or makes a new fleet
        self.rng = rng if rng is not None else random.Random()
        # group of living invaders, used for drawing and collisions
        self.invaders = pygame.sprite.Group()
        # 2D list of invaders by row and column (None = destroyed)
        self.grid: list[list[Invader | None]] = []
        # goes through each row; the layout says which kind of alien it holds
        for row, kind in enumerate(settings.FLEET_LAYOUT):
            grid_row = []
            # makes one invader for each column in this row
            for col in range(settings.FLEET_COLS):
                # works out this invader's starting position from its row and column
                x = settings.FLEET_START_X + col * settings.FLEET_H_SPACING
                y = settings.FLEET_START_Y + row * settings.FLEET_V_SPACING
                # creates the invader and store it in both the row and the group
                invader = Invader(kind, row, col, x, y)
                grid_row.append(invader)
                self.invaders.add(invader)
            # adds the finished row to the grid
            self.grid.append(grid_row)

        self.start_total = len(self.invaders) # 55: used by the speed formula
        self.direction = 1 # 1 = right, -1 = left
        self.offset_x = 0.0 # float offsets, see module docstring
        self.offset_y = 0.0
        # time in seconds until the first shot
        self.fire_timer = self._next_fire_delay()
        # time in seconds since the sprites last changed frame
        self.anim_timer = 0.0

    # rules (no window needed, tested directly)
    def alive_count(self) -> int:
        """Return how many invaders are still alive."""
        # dead invaders get removed from the group, this way its size coincides to the alive count
        return len(self.invaders)

    def current_speed(self) -> float:
        """Return the fleet's speed in px/s, which rises as invaders are destroyed.

        Ratio formula: base * start_total / alive, capped at FLEET_MAX_SPEED.
        Slow for most of the wave, then a rush near the end. Returns 0 when
        no invaders are alive, so there is never a division by zero.
        """
        # stop here if none are left, to avoid dividing by zero
        alive = self.alive_count()
        if alive == 0:
            return 0.0
        # fewer invaders alive = higher speed
        speed = settings.FLEET_BASE_SPEED * self.start_total / alive
        # prevents invaders from going faster than the maximum set speed
        return min(speed, settings.FLEET_MAX_SPEED)

    def shooters(self) -> list[Invader]:
        """Return the bottom-most living invader in each column.

        Only these may fire, so aliens never shoot through each other.
        """
        # one shooter per column will be collected here
        result = []
        # checks each column separately
        for col in range(settings.FLEET_COLS):
            for row in range(len(self.grid) - 1, -1, -1): # moves bottom row upwards
                # the first invader found from the bottom is assigned as shooter
                invader = self.grid[row][col]
                if invader is not None:
                    result.append(invader)
                    break # this column is done
        return result

    def living_bounds(self) -> tuple[float, float]:
        """Return the screen x of the leftmost and rightmost LIVING invader edges.

        Using living invaders (not the original grid) means the fleet still
        travels to the true edge after its outer columns are destroyed.
        """
        # left and right edges of living invaders
        lefts = [inv.home_x for inv in self.invaders]
        rights = [inv.home_x + inv.rect.width for inv in self.invaders]
        # furthest left and right edges, moved by the fleet's offset
        return min(lefts) + self.offset_x, max(rights) + self.offset_x

    def reached_bottom(self, y_limit: int) -> bool:
        """Return True if any invader has reached y_limit (the player's row)."""
        # set to true as soon as one invader's bottom edge reaches the limit
        return any(inv.rect.bottom >= y_limit for inv in self.invaders)

    # updates the fleet position every frame
    def update(self, dt: float, enemy_bullets: pygame.sprite.Group) -> None:
        """Move the fleet, bounce at the edges, animate and maybe fire.

        dt: seconds since the last frame.
        enemy_bullets: the shared group owned by Game; new bullets go in here.
        """
        # Nothing to do once every invader is destroyed
        if self.alive_count() == 0:
            return
        # move, animate, maybe fire
        self._move(dt)
        self._animate(dt)
        self._try_fire(dt, enemy_bullets)

    def _move(self, dt: float) -> None:
        """Move sideways; at an edge, snap to it, reverse and drop."""
        # distance needed to move this frame (set to negative when moving left)
        dx = self.current_speed() * dt * self.direction
        # Current edges of the fleet and of the play area
        left, right = self.living_bounds()
        min_x = settings.FLEET_EDGE_MARGIN
        max_x = settings.SCREEN_WIDTH - settings.FLEET_EDGE_MARGIN

        if right + dx > max_x: # would cross the right edge
            self.offset_x += max_x - right # snap exactly to the edge
            self._bounce()
        elif left + dx < min_x: # would cross the left edge
            self.offset_x += min_x - left
            self._bounce()
        else:
            self.offset_x += dx

        # moves every invader to its home position plus the new offset
        for inv in self.invaders:
            inv.place(self.offset_x, self.offset_y)

    def _bounce(self) -> None:
        """Reverse direction and step the whole fleet down."""
        # flip direction: 1 becomes -1 and -1 becomes 1
        self.direction *= -1
        # move the whole fleet down one row
        self.offset_y += settings.FLEET_DROP

    def _animate(self, dt: float) -> None:
        """Flap the invaders; the faster the fleet, the faster they flap."""
        # adds the time since the last frame
        self.anim_timer += dt
        # faster fleet = shorter time between frames (at least 0.1 s)
        interval = max(0.1, 20 / self.current_speed())
        # When enough time has passed, reset the timer and swap every sprite's frame
        if self.anim_timer >= interval:
            self.anim_timer = 0.0
            for inv in self.invaders:
                inv.animate()

    def _next_fire_delay(self) -> float:
        """Return a random number of seconds until the next shot."""
        # sets a random time between the minimum and maximum delay
        return self.rng.uniform(settings.FLEET_FIRE_MIN, settings.FLEET_FIRE_MAX)

    def _try_fire(self, dt: float, enemy_bullets: pygame.sprite.Group) -> None:
        """When the timer runs out, a random shooter fires (if under the cap)."""
        # count down; do nothing until the timer reaches zero
        self.fire_timer -= dt
        if self.fire_timer > 0:
            return
        # start the countdown to the next shot
        self.fire_timer = self._next_fire_delay()
        # skip this shot if too many invader bullets are on screen
        if len(enemy_bullets) >= settings.INVADER_BULLET_MAX:
            return
        # only the bottom invader in each column can shoot
        candidates = self.shooters()
        if not candidates:
            return
        # pick one at random and fire from just below it
        shooter = self.rng.choice(candidates)
        enemy_bullets.add(InvaderBullet(shooter.rect.centerx, shooter.rect.bottom))

    # callbacks and drawing
    def on_invader_destroyed(self, invader: Invader) -> None:
        """Callback from collisions.py: remove the invader from the grid.

        Safe to call twice for the same invader.
        """
        # empty its cell in the grid, if it is still there
        if self.grid[invader.row][invader.col] is invader:
            self.grid[invader.row][invader.col] = None
        invader.kill() # removes it from every group

    def draw(self, surface: pygame.Surface) -> None:
        """Draw every living invader."""
        # draw each invader's image at its rect position
        self.invaders.draw(surface)
