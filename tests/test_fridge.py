import io
import os
import sys

import cv2
import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from app import app  # noqa: E402
from smarthome import engines, vision  # noqa: E402

client = app.test_client()


def test_ready_recipe_ranked_first():
    r = engines.suggest_recipes("top_freezer", ["egg", "tomato", "onion"])
    assert r["recipes"][0]["ready_to_cook"]
    assert "Shakshuka" in [x["name"] for x in r["recipes"]]


def test_one_missing_allowed_two_not():
    r = engines.suggest_recipes("top_freezer", ["chicken", "rice"])  # missing onion only
    names = {x["name"]: x for x in r["recipes"]}
    assert names["Chicken and rice"]["missing"] == ["onion"]
    assert "Chicken soup" not in names  # would miss 3


def test_arabic_and_plural_names():
    r = engines.suggest_recipes("single_door", ["طماطم", "بيض", "Onions"])
    assert r["recipes"][0]["name"] == "Shakshuka" and r["recipes"][0]["ready_to_cook"]


def test_tips_depend_on_fridge_type():
    mini = engines.suggest_recipes("mini", ["egg"])["storage_tips"]
    sbs = engines.suggest_recipes("side_by_side", ["egg"])["storage_tips"]
    assert mini != sbs


def test_endpoint_typed_only():
    r = client.post("/api/analyze/fridge", data={"device_type": "mini", "ingredients": "egg, cheese, bread"})
    body = r.get_json()
    assert body["status"] == "ok" and any(x["name"] == "Cheese toast" for x in body["recipes"])


def test_no_input_is_error():
    assert client.post("/api/analyze/fridge", data={"device_type": "mini"}).get_json()["status"] == "error"


class FakeResp:
    def __init__(self, text): self._t = text
    def raise_for_status(self): pass
    def json(self): return {"content": [{"type": "text", "text": self._t}]}


def png():
    return cv2.imencode(".png", np.full((50, 50, 3), 128, np.uint8))[1].tobytes()


def test_llm_backend_parses_json(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test")
    fake = lambda *a, **k: FakeResp('Sure! {"ingredients": ["Tomato", " egg ", ""]}')
    assert vision.detect_ingredients(png(), post=fake) == ["tomato", "egg"]


def test_llm_backend_without_key(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(vision.VisionUnavailable):
        vision.detect_ingredients(png())


def test_endpoint_photo_without_key_falls_back_to_typed(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    r = client.post("/api/analyze/fridge", data={"device_type": "mini", "ingredients": "egg",
                    "image": (io.BytesIO(png()), "f.png")}, content_type="multipart/form-data")
    body = r.get_json()
    assert body["status"] == "ok" and "notes" in body
