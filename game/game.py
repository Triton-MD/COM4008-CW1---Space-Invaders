"""The Game class: the main loop and the owner of every sprite group.

SHARED FILE: everyone edits this

Responsibilities:
- Initialise pygame, the window and the clock.
- Own the shared groups: player_bullets, enemy_bullets, barriers (nobody else
  creates their own global lists).
- Own the fleet, the player, the score and the current state.
- Each frame: handle events -> update(dt) -> run the collision step -> draw.

Until R2 (player) and R3 (barriers) are merged, _create_player() and
_create_barriers() return None / an empty group, so the game still runs.
"""

import random

import pygame

import settings
from game import collisions
from game.barriers.barrier_row import build_barriers
from game.fleet.fleet import Fleet
from game.hud import HUD
from game.player.player import Player
from game.states import State, can_change


class Game:
    """Holds the whole game world and runs the main loop."""

    def __init__(self, debug=False):
        """Set up pygame, the screen, the clock and the game objects."""
        # starts pygame and opens the game window
        pygame.init()
        self.screen = pygame.display.set_mode(
            (settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))
        pygame.display.set_caption(settings.TITLE)
        # clock used to keep the game at a steady FPS to prevent any frame drops / frame rate related anomalies
        self.clock = pygame.time.Clock()
        self.hud = HUD()
        self.debug = debug

        # One random generator for the game (tests can pass a seeded one)
        self.rng = random.Random()
        # Main loop keeps going while this is True
        self.running = True
        # Build the world, then wait on the menu screen
        self.reset()
        self.state = State.MENU

    # function made for setting up a new game
    def reset(self):
        """Create a fresh world: new groups, fleet, player and barriers."""
        # shared sprite groups, owned here so every part uses the same ones
        self.player_bullets = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()
        self.barriers = self._create_barriers()
        # builds the invader fleet (R1) and the player (R2)
        self.fleet = Fleet(rng=self.rng)
        self.player = self._create_player()
        # score, wave number and respawn countdown
        self.score = 0
        self.wave = 1
        self.respawn_timer = 0.0
        self.last_lives = self.lives()

    def _create_player(self):
        """Return the Player, or None while R2's Player is still a stub."""
        player = Player()
        # the stub Player has no rect yet, so the game runs without one
        if not hasattr(player, "rect"):
            return None
        return player

    def _create_barriers(self):
        """Return the barrier group, or an empty group until R3 is merged."""
        try:
            return build_barriers(settings.SCREEN_WIDTH, settings.BARRIER_Y)
        except (NotImplementedError, AttributeError):
            # build_barriers is a stub / BARRIER_Y not in settings yet
            return pygame.sprite.Group()

    def lives(self):
        """Return the player's lives (the starting value until R2 merges)."""
        if self.player is None:
            return settings.PLAYER_LIVES
        return self.player.lives

    # manage state changes
    def change_state(self, new_state):
        """Move to new_state, refusing any change states.py doesn't allow."""
        if not can_change(self.state, new_state):
            raise ValueError(f"Can't go from {self.state} to {new_state}")
        self.state = new_state

    def start_game(self):
        """Start a new game from the menu."""
        self.reset()
        self.change_state(State.PLAYING)

    # main loop
    def run(self):
        """Main loop: keep going until the player quits."""
        while self.running:
            # time in seconds since the last frame, this way, the game speed doesn't depend on FPS
            dt = self.clock.tick(settings.FPS) / 1000
            # Read input, move everything, then draw
            self.handle_events()
            self.update(dt)
            self.draw()
        # closes the window once the loop ends
        pygame.quit()

    def handle_events(self):
        """Process the pygame event queue (quit, pause, menu keys)."""
        # checks every event since the last frame
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                self.handle_key(event.key)

    def handle_key(self, key):
        """React to one key press, depending on the current state."""
        if self.state == State.MENU:
            # Enter starts the game, Esc quits
            if key == pygame.K_RETURN:
                self.start_game()
            elif key == pygame.K_ESCAPE:
                self.running = False
        elif self.state == State.PLAYING:
            # P pauses
            if key == pygame.K_p:
                self.change_state(State.PAUSED)
        elif self.state == State.PAUSED:
            # P carries on, Esc goes back to the menu
            if key == pygame.K_p:
                self.change_state(State.PLAYING)
            elif key == pygame.K_ESCAPE:
                self.change_state(State.MENU)
        elif self.state == State.GAME_OVER:
            # Enter goes back to the menu
            if key == pygame.K_RETURN:
                self.change_state(State.MENU)

    def update(self, dt):
        """Advance the world by dt seconds, then run the one collision step."""
        if self.state == State.RESPAWNING:
            self.update_respawn(dt)
            return
        # only move things while playing
        if self.state != State.PLAYING:
            return

        # move the fleet and let it fire into the shared enemy_bullets group
        self.fleet.update(dt, self.enemy_bullets)
        # move the player (R2); it adds its own bullets to player_bullets
        if self.player is not None:
            self.player.update(dt, self.player_bullets)
        # move every bullet; off-screen bullets get removed
        self.enemy_bullets.update(dt)
        self.player_bullets.update(dt)

        # one collision step per frame; it returns the points scored
        self.score += collisions.resolve(self)

        self.check_player()
        self.check_fleet()

    def check_player(self):
        """After collisions: game over, or respawn if a life was lost."""
        if self.player is None:
            return
        if self.player.is_dead():
            self.change_state(State.GAME_OVER)
        elif self.lives() < self.last_lives:
            # life was lost this frame: pause and clear the bullets
            self.last_lives = self.lives()
            self.enemy_bullets.empty()
            self.player_bullets.empty()
            self.respawn_timer = settings.RESPAWN_DELAY
            self.change_state(State.RESPAWNING)

    def check_fleet(self):
        """Game over if the invaders land; next wave once all are destroyed."""
        if self.state != State.PLAYING:
            return
        # the landing line is the top of the player's ship if there is one
        if self.player is not None:
            landing_y = self.player.rect.top
        else:
            landing_y = settings.INVADER_LANDING_Y
        if self.fleet.reached_bottom(landing_y):
            self.change_state(State.GAME_OVER)
        elif self.fleet.alive_count() == 0:
            self.next_wave()

    def update_respawn(self, dt):
        """Count down, then bring the player back and carry on playing."""
        self.respawn_timer -= dt
        if self.respawn_timer <= 0:
            if self.player is not None:
                self.player.respawn()
            self.change_state(State.PLAYING)

    def next_wave(self):
        """Clear invader bullets and build a fresh fleet."""
        # count the new wave
        self.wave += 1
        # removes leftover invader bullets
        self.enemy_bullets.empty()
        # replaces the empty fleet with a full new one
        self.fleet = Fleet(rng=self.rng)

    # function to draw in sprites, hud, etc
    def draw(self):
        """Draw the current frame: background, sprites, HUD, then flip."""
        # clears the screen to black
        self.screen.fill(settings.BLACK)

        if self.state == State.MENU:
            self.hud.draw_message(self.screen, settings.TITLE,
                                  "Press ENTER to start")
            pygame.display.flip()
            return

        # draws barriers, invaders, the player and all bullets (invader and player bullets)
        self.barriers.draw(self.screen)
        self.fleet.draw(self.screen)
        if self.player is not None:
            self.screen.blit(self.player.image, self.player.rect)
        self.enemy_bullets.draw(self.screen)
        self.player_bullets.draw(self.screen)
        self.hud.draw(self.screen, self.score, self.lives(), self.wave)

        # messages on top for the other states
        if self.state == State.PAUSED:
            self.hud.draw_message(self.screen, "PAUSED",
                                  "P to carry on, Esc for the menu")
        elif self.state == State.GAME_OVER:
            self.hud.draw_message(self.screen, "GAME OVER",
                                  f"Score {self.score} - ENTER for the menu")

        if self.debug:
            self.hud.draw_debug(self.screen, [
                f"FPS {self.clock.get_fps():.0f}",
                f"Invaders {self.fleet.alive_count()}",
                f"Fleet speed {self.fleet.current_speed():.0f} px/s",
            ])
        # shows the finished frame
        pygame.display.flip()
