# Space Invaders

Python / pygame based game for COM4008, you move a ship along the bottom of the screen as the player while shooting a descending fleet of 55 invaders / aliens and hide behind four barriers that wear away over time. This wiki documents how we designed, built an dtested it, covering incader fleet, the player and the barriers.

## Team and requirement ownership

The brief requires us to state which member was assigned which requirement.

| Member | GitHub username | Requirement      | Code folder      |
|--------|-----------------|------------------|------------------|
| Stefan | Triton-MD       | R1 Invader fleet | `game/fleet/`    |
| Sasha  |                 | R2 Player combat | `game/player/`   |
| Yousaf |                 | R3 Barriers      | `game/barriers/` |

## How to run

```
pip install -r requirements.txt
python main.py
```

## How to run the tests

```
pytest
```