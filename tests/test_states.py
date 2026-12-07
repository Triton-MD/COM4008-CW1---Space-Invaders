"""Tests for the shared state machine: game/states.py."""

from game.states import TRANSITIONS, State, can_change


def test_every_state_has_transitions():
    # each state appears in the table, so none is a dead end
    assert set(TRANSITIONS) == set(State)


def test_normal_transitions_allowed():
    assert can_change(State.MENU, State.PLAYING)
    assert can_change(State.PLAYING, State.RESPAWNING)
    assert can_change(State.RESPAWNING, State.PLAYING)
    assert can_change(State.PLAYING, State.GAME_OVER)
    assert can_change(State.GAME_OVER, State.MENU)


def test_skipping_states_not_allowed():
    # you can't jump straight to game over from the menu, or play from it
    assert not can_change(State.MENU, State.GAME_OVER)
    assert not can_change(State.GAME_OVER, State.PLAYING)
    assert not can_change(State.PLAYING, State.MENU)
