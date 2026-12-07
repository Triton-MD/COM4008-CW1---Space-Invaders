# Testing

## Strategy

Automated unit tests per class, integration tests that step a small game
world, and a manual test log for visual things. Tests run headless
(SDL_VIDEODRIVER=dummy) locally and in GitHub Actions.

## How to run

```
pytest -v
```

## Bugs found by tests

| Bug                                     | Test type?    | Fixed? |
|-----------------------------------------|---------------|--------|
| One bullet could kill 2 invaders        | Automated     | Yes    |
| Test failed due to bullet being stub    | Automated     | Yes    |
| Integration tests broke when menu added | Automated     | Yes    |
