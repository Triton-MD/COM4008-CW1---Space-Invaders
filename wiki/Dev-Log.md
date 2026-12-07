# Dev log - In case of no commits for long term

## 16 Nov – 7 Dec

### Stefan (R1 Invader fleet)
Did: Finished the fleet: grid from FLEET_LAYOUT, side-to-side movement with
  edge bounce and drop, speed-up formula with a cap, random firing from the
  bottom invader in each column. Wrote 17 fleet tests (normal, boundary, edge).
  Added the shared game loop, states (menu/pause/respawn/game over), HUD and
  bullet classes so the game runs before R2/R3 merge. Added invader sprites,
  class diagram and speed graph.
Broke / blocked: Fleet tests failed on main because Bullet was still a
  stub. Integration tests broke when the game started on the menu. Can't
  show sprites or real collisions until Sasha's assets.image() and player merge.
Learned: pygame Rects only hold whole numbers, so slow movement rounds to
  0; I used a float offset instead. Seeding random.Random makes random firing
  testable.
Next: Merge with R2 and R3, finish collisions, prep demo
