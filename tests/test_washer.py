import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from app import app  # noqa: E402
from smarthome import engines  # noqa: E402

client = app.test_client()


def photo(white=0, black=0, red=0):
    img = np.zeros((200, 200, 3), np.uint8)
    x = 0
    for pct, col in ((white, (245, 245, 245)), (black, (20, 20, 20)), (red, (30, 30, 200))):
        w = int(200 * pct / 100)
        img[:, x:x + w] = col
        x += w
    return cv2.imencode(".png", img)[1].tobytes()


def test_three_loads_front_load():
    r = engines.plan_laundry("front_load", {"white": .5, "dark": .2, "color": .3}, "cotton", "normal")
    names = [l["name"] for l in r["loads"]]
    assert len(names) == 3
    white = next(l for l in r["loads"] if l["name"] == "Whites")
    assert white["temperature"] == "60°C" and white["program"] == "Cotton"


def test_small_group_is_merged_and_cold():
    r = engines.plan_laundry("front_load", {"white": .05, "dark": .45, "color": .5}, "cotton", "normal")
    assert all(l["name"] != "Whites" for l in r["loads"])
    colour = next(l for l in r["loads"] if l["name"] == "Colours")
    assert colour["temperature"] == "30°C"


def test_wool_limits_temp_and_spin():
    r = engines.plan_laundry("front_load", {"white": 1, "dark": 0, "color": 0}, "wool", "heavy")
    load = r["loads"][0]
    assert load["temperature"] == "30°C" and load["spin_rpm"] == 600 and load["program"].startswith("Wool")


def test_top_load_uses_labels_and_spin_cap():
    r = engines.plan_laundry("top_load_agitator", {"white": 1, "dark": 0, "color": 0}, "cotton", "normal")
    load = r["loads"][0]
    assert load["temperature"] == "Hot" and load["spin_rpm"] == 800


def test_twin_tub_manual():
    r = engines.plan_laundry("twin_tub", {"white": 0, "dark": 1, "color": 0}, "cotton", "normal")
    load = r["loads"][0]
    assert "by hand" in load["temperature"] and load["spin_rpm"] == "use the spin tub"


def test_endpoint_with_photo():
    r = client.post("/api/analyze/washer", data={
        "device_type": "front_load", "fabric": "cotton", "dirtiness": "normal",
        "image": (__import__("io").BytesIO(photo(50, 20, 30)), "pile.png")},
        content_type="multipart/form-data")
    body = r.get_json()
    assert body["status"] == "ok" and len(body["loads"]) == 3


def test_endpoint_needs_photo():
    r = client.post("/api/analyze/washer", data={"device_type": "front_load"})
    assert r.get_json()["status"] == "error"


def test_arcelik_dial_uses_real_program_names_and_dial_temps():
    r = engines.plan_laundry("arcelik_dial", {"white": .5, "dark": .2, "color": .3}, "cotton", "normal")
    by = {l["group"]: l for l in r["loads"]}
    assert by["white"]["program"].startswith("Pamuklu")
    assert by["white"]["temperature"] == "60°C"
    assert by["color"]["temperature"] == "30°C"
    w = engines.plan_laundry("arcelik_dial", {"white": 0, "dark": 0, "color": 1}, "wool", "normal")
    assert w["loads"][0]["program"].startswith("Yünlü")
    assert "Sıkma Yok" in w["loads"][0]["spin_rpm"]


def test_every_brand_profile_gives_a_plan():
    from smarthome import knowledge as K
    for t in K.WASHER_TYPES:
        r = engines.plan_laundry(t, {"white": .5, "dark": .2, "color": .3}, "cotton", "normal")
        assert r["status"] == "ok" and len(r["loads"]) == 3, t
