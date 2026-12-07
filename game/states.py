"""Game states: menu, playing, respawning, game over.

A small state machine is cleaner than a pile of booleans
(is_paused, is_dead, is_menu...), and it is a strong concept for the demo.

Suggested states: MENU, PLAYING, RESPAWNING, GAME_OVER
(optionally PAUSED, HIGH_SCORE_ENTRY).
"""

from enum import Enum, auto


class State(Enum):
    """Every state the game can be in. Game holds exactly one at a time."""

    MENU = auto()
    PLAYING = auto()
    PAUSED = auto()
    RESPAWNING = auto()
    GAME_OVER = auto()


# which states each state is allowed to move to
TRANSITIONS = {
    State.MENU: {State.PLAYING}, # press Enter to start
    State.PLAYING: {State.PAUSED, # press P
                    State.RESPAWNING, # hit, lives left
                    State.GAME_OVER}, # no lives / invaders land
    State.PAUSED: {State.PLAYING, # press P again
                   State.MENU}, # press Esc
    State.RESPAWNING: {State.PLAYING, # respawn timer finished
                       State.GAME_OVER},
    State.GAME_OVER: {State.MENU}, # press Enter
}


def can_change(current: State, new: State) -> bool:
    """Return True if the game may move from current to new."""
    # looks up the allowed targets; an unknown state allows nothing
    return new in TRANSITIONS.get(current, set())
