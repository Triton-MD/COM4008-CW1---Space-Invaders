# Requirements traceability

Each row follows one clause of a requirement from issue to design to code to test.
A marker should be able to pick any row and find every link.

| Req | Clause | Issue | Design section | Code file | Test name | Status |
|-----|--------|-------|----------------|-----------|-----------|--------|
| R1 | Full array of invaders, three alien types | #? | [Design R1: Grid building](Design-R1-Fleet#algorithm-in-plain-words) | `game/fleet/fleet.py` `Fleet.__init__`, `game/fleet/invader.py` | `test_fleet_has_55_invaders_of_three_kinds`, `test_points_match_kind`, `test_unknown_kind_rejected` | Done |
| R1 | Side-to-side movement | #? | [Design R1: Moving, reversing and dropping](Design-R1-Fleet#algorithm-in-plain-words) | `fleet.py` `_move`, `_bounce`, `living_bounds` | `test_fleet_moves_right_at_start`, `test_reverses_and_drops_at_right_edge`, `test_cleared_outer_columns_fleet_reaches_true_edge` | Done |
| R1 | Random firing at the player | #? | [Design R1: Choosing fleet shooter](Design-R1-Fleet#algorithm-in-plain-words) | `fleet.py` `shooters`, `_try_fire` | `test_only_bottom_invader_in_each_column_fires`, `test_column_with_one_invader_left_still_fires`, `test_seeded_rng_gives_same_shots`, `test_enemy_bullet_cap_respected` | Done |
| R1 | Speed rises as invaders are destroyed | #? | [Design R1: Speeding up](Design-R1-Fleet#algorithm-in-plain-words) | `fleet.py` `current_speed` | `test_speed_rises_after_each_kill`, `test_speed_capped_with_one_invader_left`, `test_zero_invaders_no_division_by_zero` | Done |
| R2  | Continuous multiple bullets | # | [Design R2](Design-R2-Player) | `game/player/player.py` | | |
| R2  | Invaders die when shot | # | | | | |
| R2  | Player loses a life and respawns when hit | # | | | | |
| R2  | Game ends when lives run out | # | | | | |
| R3  | Four barriers | # | [Design R3](Design-R3-Barriers) | `game/barriers/barrier_row.py` | | |
| R3  | Barriers erode when hit by either side | # | | | | |
