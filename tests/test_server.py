import io
import os
import sys
import time

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from app import app  # noqa: E402
from smarthome import base, i18n, vision  # noqa: E402

client = app.test_client()


def test_huge_upload_is_refused_with_a_message():
    r = client.post("/api/analyze/washer", data={"device_type": "lg", "image": (io.BytesIO(b"0" * (16 * 1024 * 1024)), "a.jpg")},
                    content_type="multipart/form-data")
    assert r.status_code == 413 and r.get_json()["status"] == "error"


def test_long_text_is_refused():
    r = client.post("/api/analyze/fridge", data={"device_type": "mini", "ingredients": "egg," * 200})
    assert r.status_code == 400 and r.get_json()["status"] == "error"


def test_crash_becomes_json(monkeypatch):
    def boom(*a): raise RuntimeError("secret detail")
    monkeypatch.setattr(base.get("fridge"), "analyze", boom)
    monkeypatch.setitem(app.config, "PROPAGATE_EXCEPTIONS", False)
    r = client.post("/api/analyze/fridge", data={"device_type": "mini"})
    assert r.status_code == 500 and r.get_json()["status"] == "error" and "secret" not in r.get_data(as_text=True)


def test_unknown_page_is_still_404():
    assert client.get("/nope").status_code == 404


def test_translate_rejects_odd_bodies():
    for body in ([1], "x", {"result": "x"}):
        assert client.post("/api/translate", json=body).status_code == 400


def test_translate_is_fast_on_hostile_text():
    start = time.perf_counter()
    i18n.t("a: 1°C / 1 min, " * 150 + "x", "ar")
    assert time.perf_counter() - start < 1


def test_server_messages_are_translated():
    for m in ("The photo is too large (15 MB maximum).", "The text is too long (500 characters maximum).",
              "Something went wrong on the server.", "The photo could not be analysed right now."):
        assert m in i18n.TR


def test_decimal_comma_is_accepted():
    r = client.post("/api/analyze/wardrobe", data={"device_type": "daily", "items": "shirt, jeans", "temp_c": "28,5"})
    assert r.get_json()["status"] == "ok"


@pytest.mark.parametrize("reply", [{"content": None}, {"content": []}, {"content": [{"type": "text", "text": "no json"}]}])
def test_bad_model_reply_is_handled(monkeypatch, reply):
    import cv2
    import numpy as np
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test")

    class Resp:
        def raise_for_status(self): pass
        def json(self): return reply
    png = cv2.imencode(".png", np.zeros((20, 20, 3), np.uint8))[1].tobytes()
    with pytest.raises(vision.VisionUnavailable):
        vision.detect_foods(png, post=lambda *a, **k: Resp())


def test_model_list_of_wrong_type_is_empty():
    assert vision._names({"foods": "chicken"}, "foods") == [] and vision._names({}, "foods") == []
