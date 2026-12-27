import os
import sys

import cv2
import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from smarthome import vision  # noqa: E402


def png(img):
    return cv2.imencode(".png", img)[1].tobytes()


def pile(white=0, black=0, red=0, size=200):
    """Fake photo: vertical stripes of white / black / red clothes (BGR)."""
    parts = [(white, (245, 245, 245)), (black, (20, 20, 20)), (red, (30, 30, 200))]
    img = np.zeros((size, size, 3), np.uint8)
    x = 0
    for width_pct, colour in parts:
        w = int(size * width_pct / 100)
        img[:, x:x + w] = colour
        x += w
    return png(img)


def test_all_white():
    r = vision.laundry_colours(pile(white=100))
    assert r["white"] > 0.95


def test_mixed_pile_close_to_truth():
    r = vision.laundry_colours(pile(white=50, black=20, red=30))
    assert r["white"] == pytest.approx(0.5, abs=0.08)
    assert r["dark"] == pytest.approx(0.2, abs=0.08)
    assert r["color"] == pytest.approx(0.3, abs=0.08)


def test_shares_sum_to_one():
    r = vision.laundry_colours(pile(white=40, black=40, red=20))
    assert sum(r.values()) == pytest.approx(1.0, abs=0.01)


def test_bad_input():
    with pytest.raises(ValueError):
        vision.laundry_colours(b"not an image")
    with pytest.raises(ValueError):
        vision.laundry_colours(b"")


@pytest.mark.parametrize("bgr, expected", [
    ((245, 245, 245), "white"),
    ((170, 175, 180), "white"),  # white in the shade
    ((190, 175, 165), "white"),  # white in bluish shade
    ((190, 225, 245), "white"),  # white under a warm bulb
    ((165, 210, 240), "white"),  # white under a very warm bulb
    ((150, 150, 150), "dark"),   # grey
    ((20, 20, 20), "dark"),
    ((140, 176, 195), "color"),  # khaki
    ((110, 160, 200), "color"),  # tan
    ((150, 240, 250), "color"),  # pastel yellow
    ((203, 192, 255), "color"),  # pastel pink
    ((230, 200, 170), "color"),  # light blue
    ((120, 80, 50), "color"),    # jeans
])
def test_classify_colour_in_realistic_light(bgr, expected):
    assert vision.classify_colour(bgr) == expected


def test_unevenly_lit_white_pile_stays_white():
    """White fabric fading into shade, under a warm bulb, with camera noise."""
    light = np.linspace(1.0, 0.9, 200)[None, :, None]
    noise = np.random.default_rng(0).normal(0, 4, (200, 200, 3))
    for tint in ((190, 225, 245), (200, 205, 208)):
        img = np.clip(np.array(tint) * light + noise, 0, 255).astype(np.uint8)
        assert vision.laundry_colours(png(img))["white"] > 0.95
