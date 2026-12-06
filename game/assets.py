"""Loads each image and sound once, by name.

This is the ONLY file that knows file paths. Everyone else asks for an asset by
name, e.g. assets.image("invader_a_1"), so moving or renaming files means
changing one place.

Asset names are lowercase with underscores and a frame number:
    assets/images/invaders/invader_a_1.png, invader_a_2.png, ...
"""

from pathlib import Path
import pygame

# Project root / assets, worked out from this file's location so it works
# no matter where Python is started from.
ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
IMAGES_DIR = ASSETS_DIR / "images"
SOUNDS_DIR = ASSETS_DIR / "sounds"
FONTS_DIR = ASSETS_DIR / "fonts"

_image_cache: dict[str,pygame.Surface] = {} 

def image(name:str) -> pygame.Surface:
    """Return the pygame Surface for the named image, loading it on first use.

    TODO: search IMAGES_DIR for f"{name}.png", load with
    pygame.image.load(...).convert_alpha(), cache it in a dict.
    """
    if name in _image_cache:
        return _image_cache[name]

    results = list(IMAGES_DIR.rglob(f"{name}.png")) # list of matching results / None if not found
    
    if not results:
        raise FileNotFoundError
        
    _image_cache[name] = pygame.image.load(results[0]).convert_alpha() # store the result in cache and return
    return _image_cache[name]


def sound(name):
    """Return the pygame Sound for the named sound, loading it on first use."""
    raise NotImplementedError


def font(name, size):
    """Return a pygame Font of the given size (fall back to the default font)."""
    raise NotImplementedError
