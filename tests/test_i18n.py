import itertools
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from app import app  # noqa: E402
from smarthome import base, engines, i18n, knowledge as K  # noqa: E402

client = app.test_client()
ALLOWED = re.compile(r"^(\d+°C|\d+|[\d.]+)$")  # numbers/temperatures are the same in every language


def strings(obj, key=None):
    if isinstance(obj, str):
        if key not in i18n.SKIP_KEYS:
            yield obj
    elif isinstance(obj, list):
        for x in obj:
            yield from strings(x, key)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from strings(v, k)


def all_engine_outputs():
    """Run every engine over many inputs so we can check every sentence has a translation."""
    for dt, fab, dirt in itertools.product(K.WASHER_TYPES, K.FABRICS, ("light", "normal", "heavy")):
        for shares in ({"white": .5, "dark": .2, "color": .3}, {"white": .05, "dark": .45, "color": .5},
                       {"white": .5, "dark": .45, "color": .05}, {"white": 0, "dark": 0, "color": 1}):
            yield engines.plan_laundry(dt, shares, fab, dirt)
    pool = sorted({i for r in K.RECIPES for i in r["requires"] + r["optional"]})
    for dt in K.FRIDGE_TIPS:
        yield engines.suggest_recipes(dt, pool, max_missing=9)
        for r in K.RECIPES:
            yield engines.suggest_recipes(dt, r["requires"] + r["optional"])
        yield engines.suggest_recipes(dt, ["zzz"])
    for dt in K.OVEN_TYPES:
        for f in K.FOODS:
            yield engines.plan_oven(dt, [f])
            yield engines.plan_oven(dt, [f, "sushi"], 1.5)
        yield engines.plan_oven(dt, ["chicken", "potatoes"])
        yield engines.plan_oven(dt, ["pizza", "cake"])
        yield engines.plan_oven(dt, ["sushi"])
    closet = ["white shirt", "blue jeans", "sneakers", "sandals", "black jacket", "yellow raincoat", "shorts"]
    for occ, temp, rain in itertools.product(("daily", "formal", "sport"), (2, 20, 35), (False, True)):
        yield engines.plan_outfit(closet, temp, rain, occ)
    yield engines.plan_outfit(["white shirt", "blue jeans"], 5)
    yield engines.plan_outfit(["white shirt"], 25)
    for dt, sp, soil, sym in itertools.product(("indoor", "outdoor", "succulent"),
                                               list(K.PLANTS) + ["zorblax", ""], ("dry", "moist", "wet"),
                                               ("none", *K.SYMPTOM_ADVICE)):
        yield engines.plan_plant(dt, sp, soil, sym)


def test_every_engine_sentence_is_translated():
    missing = set()
    for out in all_engine_outputs():
        # these fields only echo what the user typed ("white shirt", "zorblax"), so they stay as typed
        out = {k: v for k, v in out.items()
               if not (k == "summary" and "outfit" in out) and not (k == "plant" and v == "zorblax") and k != "ingredients"}
        for s in strings(out):
            if ALLOWED.match(s):
                continue
            # covered = has an entry (a few words are legitimately identical, e.g. "pizza" in Turkish)
            if s not in i18n.TR and not any(rx.match(s) for rx, _ in i18n.PATTERNS):
                missing.add(s)
    assert missing == set(), missing


def test_catalogue_translated_but_ids_untouched():
    en = client.get("/api/appliances").get_json()
    ar = client.get("/api/appliances?lang=ar").get_json()
    tr = client.get("/api/appliances?lang=tr").get_json()
    assert [a["id"] for a in en] == [a["id"] for a in ar] == [a["id"] for a in tr]
    assert ar[0]["name"] != en[0]["name"] and tr[0]["name"] == "Çamaşır makinesi"
    washer_en = next(a for a in en if a["id"] == "washer")
    washer_ar = next(a for a in ar if a["id"] == "washer")
    assert [t["id"] for t in washer_en["types"]] == [t["id"] for t in washer_ar["types"]]
    soil_en = next(f for a in en if a["id"] == "plants" for f in a["fields"] if f["name"] == "soil")
    soil_tr = next(f for a in tr if a["id"] == "plants" for f in a["fields"] if f["name"] == "soil")
    assert [o[0] for o in soil_en["options"]] == [o[0] for o in soil_tr["options"]] == ["dry", "moist", "wet"]
    assert soil_tr["options"][0][1] == "Kuru"


def test_translate_endpoint_and_codes_preserved():
    r = engines.plan_laundry("front_load", {"white": .5, "dark": .2, "color": .3}, "cotton", "normal")
    ar = client.post("/api/translate", json={"result": r, "lang": "ar"}).get_json()
    assert ar["status"] == "ok" and ar["loads"][0]["group"] == "white" and ar["loads"][0]["name"] == "الأبيض"
    assert ar["summary"].startswith("3 دفعة")
    assert client.post("/api/translate", json={"lang": "ar"}).status_code == 400
    assert client.post("/api/translate", json={"result": r, "lang": "xx"}).get_json()["loads"][0]["name"] == "Whites"


def test_user_typed_text_is_not_touched():
    out = engines.plan_outfit(["white shirt", "blue jeans"], 25)
    tr = i18n.translate(out, "tr")
    assert [o["item"] for o in tr["outfit"]] == ["white shirt", "blue jeans"]
    assert [o["category"] for o in tr["outfit"]] == ["top", "bottom"]


def test_turkish_and_arabic_input_understood():
    assert engines.parse_clothing("beyaz gömlek")["type"] == "shirt"
    assert engines.parse_clothing("beyaz gömlek")["colour"] == "white"
    assert engines.parse_clothing("siyah kot pantolon")["type"] == "jeans"
    assert engines.parse_clothing("spor ayakkabı")["type"] == "sneakers"
    assert engines.match_food("tavuk") == "chicken" and engines.match_food("köfte") == "kofta"
    assert engines.match_plant("fesleğen") == "basil"
    r = engines.suggest_recipes("mini", ["domates", "yumurta", "soğan"])
    assert r["recipes"][0]["ready_to_cook"]
    assert i18n.t("Shakshuka", "tr").startswith("Domatesli")
