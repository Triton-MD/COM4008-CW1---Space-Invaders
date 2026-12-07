"""Entry point for the game.

Run from the project root with:  python main.py

This file stays tiny on purpose (about 10 lines). All it does is create the
Game object and start its main loop. Everything else lives in the game/ package,
so tests can import the game without opening a window.
"""

# Full-path imports (game.game) work the same here and in tests/, as long as
# you always run from the project root.
import sys

from game.game import Game


def main():
    """Create the Game and run it until the player quits."""
    # "python main.py --debug" shows FPS, invader count and fleet speed
    debug = "--debug" in sys.argv
    game = Game(debug=debug)
    game.run()


if __name__ == "__main__":
    main()
