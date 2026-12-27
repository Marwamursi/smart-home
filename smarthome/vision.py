"""Perception layer: turns an image into structured data the engines can use.

Local (offline) analysis lives here. A Vision-LLM backend can be plugged in later
behind the same functions, without touching the engines.
"""
import base64
import functools
import json
import logging
import os

# A tiny file can claim to be a gigantic picture; refuse it before it fills the memory.
os.environ.setdefault("OPENCV_IO_MAX_IMAGE_PIXELS", str(64_000_000))

import cv2  # noqa: E402  (must come after the limit above)
import numpy as np  # noqa: E402
import requests  # noqa: E402
from sklearn.cluster import KMeans  # noqa: E402

log = logging.getLogger(__name__)

MAX_SIDE = 320  # small is enough for colour statistics and keeps it fast


def load_image(image_bytes, max_side=MAX_SIDE):
    """bytes -> BGR numpy array no larger than max_side (or raise ValueError)."""
    if not image_bytes:
        raise ValueError("empty image")
    arr = np.frombuffer(image_bytes, dtype=np.uint8)
    try:
        img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    except cv2.error:  # e.g. over the pixel limit
        img = None
    if img is None:
        raise ValueError("could not decode image")
    h, w = img.shape[:2]
    scale = max_side / max(h, w)
    if scale < 1:
        img = cv2.resize(img, (max(1, int(w * scale)), max(1, int(h * scale))), interpolation=cv2.INTER_AREA)
    return img


def classify_colour(bgr):
    """One BGR colour -> 'white' | 'dark' | 'color' (the three laundry groups)."""
    pixel = np.uint8([[bgr]])
    hue, s, v = (float(x) for x in cv2.cvtColor(pixel, cv2.COLOR_BGR2HSV)[0, 0])
    hue, s, v = hue * 2, s / 255, v / 255  # degrees, 0-1, 0-1
    if s < 0.18:                      # low saturation = grey scale
        if v > 0.68:                  # whites in the shade are about 0.7
            return "white"
        return "dark"                 # black and grey wash together
    # White under a warm bulb looks cream. Only bright pixels count: a dim one could be khaki,
    # and washing a white item cool is harmless while washing khaki hot is not.
    if 20 <= hue <= 48 and s < 0.34 and v > 0.85:
        return "white"
    if v < 0.22:                      # very dark, whatever the hue
        return "dark"
    return "color"


def light_surface(img):
    """Mask of the light sheet/table the clothes lie on, or None if there is no such surface.

    Starts at the edges of the photo and spreads while neighbouring pixels hardly differ, so it crosses
    soft wrinkles but stops where the clothes begin. It counts as a surface only if it reaches the left
    and right edges plus the top or bottom one, and a real pile is left over.
    """
    h, w = img.shape[:2]
    smooth = cv2.bilateralFilter(img, 7, 30, 5)
    darkest = img.min(axis=2).astype(float)
    whitish = (img.max(axis=2) > 150) & (darkest > 0.66 * img.max(axis=2))  # light and barely coloured
    mask = np.zeros((h + 2, w + 2), np.uint8)
    edge = [(x, y) for x in range(0, w, 6) for y in (0, h - 1)] + [(x, y) for y in range(0, h, 6) for x in (0, w - 1)]
    for x, y in edge:
        if whitish[y, x] and not mask[y + 1, x + 1]:
            cv2.floodFill(smooth, mask, (x, y), 0, (4,) * 3, (4,) * 3, 4 | cv2.FLOODFILL_MASK_ONLY | (1 << 8))
    found = mask[1:-1, 1:-1]
    left, right, top, bottom = (side.mean() > 0.15 for side in (found[:, 0], found[:, -1], found[0], found[-1]))
    if not (left and right and (top or bottom)):
        return None
    clothes = cv2.morphologyEx(1 - found, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))  # drop seams and specks
    share = clothes.mean()
    return clothes == 0 if 0.15 < share < 0.9 else None


def printed_fabric(img, clothes):
    """Mask of patterned areas: brightness jumps up and down within a few pixels, over an area
    wider than the simple border between two garments."""
    grey = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    weight = clothes.astype(np.float32)
    blur = functools.partial(cv2.GaussianBlur, ksize=(0, 0), sigmaX=4)
    n = np.maximum(blur(weight), 1e-3)
    mean = blur(grey * weight) / n
    spread = np.sqrt(np.maximum(blur(grey * grey * weight) / n - mean ** 2, 0))
    busy = ((spread > 38) & clothes).astype(np.uint8)
    return cv2.morphologyEx(busy, cv2.MORPH_OPEN, np.ones((19, 19), np.uint8)) > 0


def analyse_laundry(image_bytes, k=4, crop=0.08):
    """(shares, ignored): see laundry_colours; `ignored` tells if a light surface was left out."""
    # `crop` removes a border so the floor/bed around the pile counts less
    img = load_image(image_bytes)
    h, w = img.shape[:2]
    dy, dx = int(h * crop), int(w * crop)
    inner = (slice(dy, h - dy), slice(dx, w - dx))
    surface = light_surface(img)
    if surface is not None and surface[inner].mean() > 0.95:  # nothing left to look at
        surface = None
    clothes = np.ones((h, w), bool) if surface is None else ~surface
    printed = printed_fabric(img, clothes)
    plain = img[inner][(clothes & ~printed)[inner]].astype(np.float32)
    total = clothes[inner].sum()

    # A print mixes white, dark and colour in one garment: it belongs in the coloured load.
    result = {"white": 0.0, "dark": 0.0, "color": float((clothes & printed)[inner].sum() / total)}
    if len(plain):
        k = max(1, min(k, len(np.unique(plain, axis=0))))
        km = KMeans(n_clusters=k, n_init=3, random_state=0).fit(plain)
        counts = np.bincount(km.labels_, minlength=k) / total
        for centre, share in zip(km.cluster_centers_, counts):
            result[classify_colour(np.clip(centre, 0, 255).astype(np.uint8).tolist())] += float(share)
    return {name: round(share, 3) for name, share in result.items()}, surface is not None


def laundry_colours(image_bytes):
    """Share of white / dark / coloured clothes in a photo.

    Returns {"white": f, "dark": f, "color": f} with fractions summing to 1.
    """
    return analyse_laundry(image_bytes)[0]


# --- Vision-LLM backend (for things OpenCV cannot recognise: food, plants...) --------------
API_URL = "https://api.anthropic.com/v1/messages"


class VisionUnavailable(Exception):
    """No API key / no network / bad reply. The caller falls back to manual input."""


def _to_jpeg_b64(image_bytes, max_side=1024):
    img = load_image(image_bytes, max_side)
    return base64.b64encode(cv2.imencode(".jpg", img)[1].tobytes()).decode()


def ask_vision_llm(image_bytes, prompt, post=requests.post):
    """Send one image + prompt to the model and parse a JSON object from the reply."""
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise VisionUnavailable("No ANTHROPIC_API_KEY set.")
    body = {
        "model": os.environ.get("SMARTHOME_MODEL", "claude-sonnet-5-6"),
        "max_tokens": 4000,  # the model's thinking counts towards this, so leave room for the answer
        "output_config": {"effort": "low"},  # naming what is in a photo needs little thinking
        "messages": [{"role": "user", "content": [
            {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                         "data": _to_jpeg_b64(image_bytes)}},
            {"type": "text", "text": prompt + "\nReply with a single JSON object and nothing else."},
        ]}],
    }
    try:
        resp = post(API_URL, json=body, timeout=60,
                    headers={"x-api-key": key, "anthropic-version": "2023-06-01"})
        resp.raise_for_status()
        text = "".join(b.get("text", "") for b in resp.json()["content"])
        return json.loads(text[text.index("{"):text.rindex("}") + 1])
    except (requests.RequestException, KeyError, TypeError, ValueError) as e:
        log.warning("vision model call failed: %s", e)  # details go to the log, not to the visitor
        raise VisionUnavailable("The photo could not be analysed right now.") from e


def _names(data, key):
    """The list of names under `key`, cleaned; [] if the model answered with something else."""
    items = data.get(key)
    return [str(i).strip().lower() for i in items if str(i).strip()] if isinstance(items, list) else []


def detect_ingredients(image_bytes, post=requests.post):
    """Photo of the fridge/table -> list of food names (lowercase English, singular)."""
    data = ask_vision_llm(
        image_bytes,
        "List every distinct food or drink ingredient visible in this photo. "
        'Use lowercase English singular names, e.g. {"ingredients": ["tomato", "egg", "milk"]}.',
        post)
    return _names(data, "ingredients")


def detect_foods(image_bytes, post=requests.post):
    """Photo of a dish/tray -> list of food names to be cooked."""
    data = ask_vision_llm(
        image_bytes,
        "Which food items in this photo are going to be baked or cooked in an oven? "
        'Use short lowercase English names, e.g. {"foods": ["chicken", "potatoes"]}.', post)
    return _names(data, "foods")


def detect_clothes(image_bytes, post=requests.post):
    """Photo of the wardrobe -> list like ['white shirt', 'black jeans']."""
    data = ask_vision_llm(
        image_bytes,
        "List each clothing item visible, with its colour. "
        'Use short lowercase English, e.g. {"items": ["white shirt", "blue jeans", "black sneakers"]}.', post)
    return _names(data, "items")


def detect_plant(image_bytes, post=requests.post):
    """Photo of a plant -> (species, symptom) using our own symptom keys."""
    data = ask_vision_llm(
        image_bytes,
        "Identify this plant and any visible problem. Answer as "
        '{"species": "common english name", "symptom": one of '
        '"none","yellow_leaves","brown_tips","drooping","spots","pests"}.', post)
    return str(data.get("species", "")).strip().lower(), str(data.get("symptom", "none")).strip().lower()
