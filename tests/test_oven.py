import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from app import app  # noqa: E402
from smarthome import engines, i18n  # noqa: E402

client = app.test_client()


def test_conventional_chicken_scales_with_weight():
    a = engines.plan_oven("conventional", ["chicken"], 1.0)["plans"][0]
    b = engines.plan_oven("conventional", ["chicken"], 2.0)["plans"][0]
    assert a["temperature_c"] == 200 and b["minutes"] > a["minutes"]


def test_fan_is_cooler_and_faster():
    conv = engines.plan_oven("conventional", ["cake"])["plans"][0]
    fan = engines.plan_oven("fan", ["cake"])["plans"][0]
    assert fan["temperature_c"] == conv["temperature_c"] - 20 and fan["minutes"] <= conv["minutes"]
    assert fan["mode"].startswith("Fan")


def test_gas_has_gas_mark():
    p = engines.plan_oven("gas", ["pizza"])["plans"][0]
    assert p["temperature_c"] == 240 and p["gas_mark"] == 9


def test_air_fryer_is_fastest():
    conv = engines.plan_oven("conventional", ["potatoes"])["plans"][0]
    air = engines.plan_oven("air_fryer", ["potatoes"])["plans"][0]
    assert air["minutes"] < conv["minutes"] and air["temperature_c"] < conv["temperature_c"]


def test_arabic_food_names_and_fahrenheit():
    p = engines.plan_oven("conventional", ["دجاج"], 1.5)["plans"][0]
    assert p["food"] == "chicken" and p["temperature_f"] == 392


def test_combined_cooking_close_temps():
    r = engines.plan_oven("conventional", ["chicken", "potatoes"], 1.5)
    assert r["combined"]["temperature_c"] == 200 and "together" in r["combined"]["message"]


def test_combined_cooking_far_temps():
    r = engines.plan_oven("conventional", ["pizza", "cake"])
    assert r["combined"]["temperature_c"] is None


def test_unknown_food():
    assert engines.plan_oven("fan", ["sushi"])["status"] == "error"
    r = engines.plan_oven("fan", ["sushi", "fish"])
    assert r["status"] == "ok" and any("sushi" in n for n in r["notes"])


def test_endpoint_and_bad_weight():
    ok = client.post("/api/analyze/oven", data={"device_type": "gas", "food": "roast", "weight_kg": "1.5"}).get_json()
    assert ok["status"] == "ok" and ok["plans"][0]["gas_mark"] == 4
    bad = client.post("/api/analyze/oven", data={"device_type": "gas", "food": "roast", "weight_kg": "abc"}).get_json()
    assert bad["status"] == "error"


def test_every_oven_type_gives_a_plan_with_mode_names():
    from smarthome import knowledge as K
    for t in K.OVEN_TYPES:
        r = engines.plan_oven(t, ["chicken", "pizza"], 1.5)
        assert r["status"] == "ok", t
    assert "Alt-üst" in engines.plan_oven("arcelik_oven", ["chicken"], 1.5)["plans"][0]["mode"]


def test_weight_limit_per_food():
    assert engines.plan_oven("fan", ["chicken"], 4)["status"] == "ok"
    assert engines.plan_oven("fan", ["roast"], 6)["status"] == "ok"
    assert engines.plan_oven("fan", ["pizza"], 10)["status"] == "ok"  # weight is not used for pizza
    for food, kg in (("chicken", 4.5), ("roast", 10)):
        r = engines.plan_oven("fan", [food], kg)
        assert r["status"] == "error" and "limit" in r["message"]
        for lang in ("ar", "tr"):
            assert i18n.t(r["message"], lang) != r["message"]


def test_endpoint_rejects_impossible_weights():
    for kg in ("nan", "inf", "0", "-1", "10"):
        r = client.post("/api/analyze/oven", data={"device_type": "fan", "food": "chicken", "weight_kg": kg}).get_json()
        assert r["status"] == "error", kg
