import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from app import app  # noqa: E402
from smarthome import engines, i18n  # noqa: E402

client = app.test_client()
CLOSET = ["white shirt", "red t-shirt", "blue jeans", "black trousers", "shorts", "black sneakers",
          "sandals", "grey sweater", "black jacket", "yellow raincoat", "formal shoes"]


def names(r):
    return [o["item"] for o in r["outfit"]]


def test_hot_day_no_outer_light_clothes():
    r = engines.plan_outfit(CLOSET, 34, False, "daily")
    got = names(r)
    assert "shorts" in got and not any(c["category"] == "outer" for c in r["outfit"])


def test_cold_day_has_outer_and_warm_top():
    r = engines.plan_outfit(CLOSET, 5, False, "daily")
    cats = {c["category"] for c in r["outfit"]}
    assert "outer" in cats and "grey sweater" in names(r)


def test_rain_avoids_sandals_and_takes_raincoat():
    r = engines.plan_outfit(CLOSET, 20, True, "daily")
    assert "sandals" not in names(r) and "yellow raincoat" in names(r)


def test_formal_prefers_formal_pieces():
    r = engines.plan_outfit(CLOSET, 22, False, "formal")
    assert "formal shoes" in names(r) and "white shirt" in names(r)


def test_arabic_items_and_colours():
    p = engines.parse_clothing("قميص ابيض")
    assert p["type"] == "shirt" and p["colour"] == "white"


def test_missing_bottom_is_error():
    assert engines.plan_outfit(["white shirt"], 25)["status"] == "error"


def test_no_jacket_warning_when_cold():
    r = engines.plan_outfit(["white shirt", "blue jeans", "sneakers"], 8)
    assert any("jacket" in w for w in r["warnings"])


def test_plant_dry_soil_water_now():
    r = engines.plan_plant("indoor", "pothos", "dry")
    assert r["water_now"] and r["water_every_days"] == 7


def test_plant_wet_soil_do_not_water_and_diagnosis():
    r = engines.plan_plant("indoor", "pothos", "wet", "yellow_leaves")
    assert not r["water_now"] and any("overwatering" in n for n in r["notes"])


def test_outdoor_waters_more_often_and_succulent_rule():
    indoor = engines.plan_plant("indoor", "rose", "moist")["water_every_days"]
    outdoor = engines.plan_plant("outdoor", "rose", "moist")["water_every_days"]
    assert outdoor < indoor
    assert "completely dry" in engines.plan_plant("succulent", "cactus", "wet")["action"]


def test_unknown_species_still_helps():
    r = engines.plan_plant("indoor", "zorblax", "dry")
    assert r["status"] == "ok" and any("not recognised" in n for n in r["notes"])


def test_endpoints_and_index():
    assert client.get("/").status_code == 200
    w = client.post("/api/analyze/wardrobe", data={"device_type": "daily", "items": "white shirt, blue jeans, sneakers", "temp_c": "28"}).get_json()
    assert w["status"] == "ok"
    p = client.post("/api/analyze/plants", data={"device_type": "indoor", "species": "ريحان", "soil": "dry"}).get_json()
    assert p["status"] == "ok" and p["plant"] == "basil"
    assert client.post("/api/analyze/plants", data={"device_type": "indoor", "soil": "mud"}).get_json()["status"] == "error"


def test_wardrobe_temperature_limits():
    def ask(temp):
        return client.post("/api/analyze/wardrobe", data={
            "device_type": "daily", "items": "white shirt, blue jeans", "temp_c": temp}).get_json()
    for temp in ("-30", "50", "", "28.5"):
        assert ask(temp)["status"] == "ok", temp
    for temp in ("nan", "inf", "-31", "500", "abc"):
        r = ask(temp)
        assert r["status"] == "error", temp
        assert i18n.t(r["message"], "ar") != r["message"] and i18n.t(r["message"], "tr") != r["message"]
