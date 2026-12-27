import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from app import app  # noqa: E402

client = app.test_client()


def test_catalogue_lists_all_appliances():
    data = client.get("/api/appliances").get_json()
    ids = {a["id"] for a in data}
    assert {"washer", "fridge", "oven", "wardrobe", "plants"} <= ids
    washer = next(a for a in data if a["id"] == "washer")
    assert len(washer["types"]) >= 5


def test_analyze_validates_type():
    r = client.post("/api/analyze/washer", data={"device_type": "nonsense"})
    assert r.status_code == 400


def test_analyze_unknown_appliance():
    assert client.post("/api/analyze/toaster", data={"device_type": "x"}).status_code == 404


def test_base_appliance_default_is_stub():
    from smarthome.base import Appliance

    class Dishwasher(Appliance):
        id, name, types = "dishwasher", "Dishwasher", {"std": "Standard"}

    assert Dishwasher().analyze("std", {})["status"] == "not_implemented"


def test_frontend_files_are_served():
    assert client.get("/").status_code == 200
    assert client.get("/static/style.css").status_code == 200
    assert client.get("/static/app.js").status_code == 200
    assert client.get("/static/anim.js").status_code == 200
    assert client.get("/static/ui-text.js").status_code == 200
