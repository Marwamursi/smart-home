"""Decision logic. Takes structured data in, returns a recommendation (no image code here)."""
import itertools
import math

from . import knowledge as K, textmatch

MIN_LOAD_SHARE = 0.12  # a colour group smaller than this is merged into a neighbour


def temp_label(celsius):
    """For machines with Cold/Warm/Hot selectors instead of degrees."""
    return "Cold" if celsius <= 30 else "Warm" if celsius <= 40 else "Hot"


def _merge_small_groups(shares):
    """Merge tiny groups so the user doesn't run 3 half-empty loads."""
    shares = dict(shares)
    merge_into = {"white": "color", "dark": "color", "color": "dark"}
    notes = []
    for group in ("white", "dark", "color"):
        if 0 < shares[group] < MIN_LOAD_SHARE:
            target = merge_into[group]
            shares[target] += shares[group]
            shares[group] = 0.0
            notes.append(f"Only a few {group} items: washed with the {target} load, cold, to protect colours.")
    return shares, notes


def plan_laundry(device_type, shares, fabric="cotton", dirtiness="normal"):
    """shares: {"white","dark","color"} fractions. Returns the wash plan."""
    machine = K.WASHER_TYPES[device_type]
    fab = K.FABRICS[fabric]
    total = sum(shares.values()) or 1.0
    shares = {g: shares.get(g, 0.0) / total for g in ("white", "dark", "color")}
    merged, notes = _merge_small_groups(shares)

    loads = []
    for group in ("white", "color", "dark"):
        share = merged[group]
        if share <= 0:
            continue
        base = K.GROUP_TEMPS[group][dirtiness]
        # a group that absorbed another one must wash cold, whatever the fabric allows
        absorbed = shares[group] < MIN_LOAD_SHARE or merged[group] > shares[group] + 1e-9
        temp = min(base, fab["max_temp"], 30 if absorbed else 99)
        spin = None if machine["max_spin"] is None else min(fab["spin"], machine["max_spin"])
        if machine.get("dial_temps"):  # round DOWN to a value the dial really has
            temp = max([d for d in machine["dial_temps"] if d <= temp] or [machine["dial_temps"][0]])

        tips = []
        if group == "dark" or fabric == "denim":
            tips.append("Turn items inside out and use a detergent for darks.")
        if group == "white" and temp > 40:
            tips.append("Check the pile for light grey, cream or beige items: in a photo they look white, so wash them at 30-40°C instead.")
        if group == "color":
            tips.append("Wash new coloured items separately the first time: they may bleed.")
        if dirtiness == "heavy":
            tips.append("Heavily soiled: add a pre-wash or extra rinse if your machine has it.")
        if fab["tip"]:
            tips.append(fab["tip"])
        extras = machine.get("extras", {})
        if dirtiness == "heavy" and "heavy" in extras:
            tips.append(extras["heavy"])
        if fabric in ("delicate", "silk", "wool") and "delicate" in extras:
            tips.append(extras["delicate"])
        program = machine["programs"][fab["program"]]
        if (machine.get("quick") and dirtiness == "light" and fab["program"] in ("cotton", "synthetics")
                and group != "white"):
            tips.append(f"Lightly worn and a small load (up to ~2 kg)? The quick program {machine['quick']} "
                        "saves time and energy.")

        mode = machine["temp_mode"]
        temperature = (f"{temp}°C" if mode == "degrees"
                       else temp_label(temp) if mode == "label"
                       else f"{temp_label(temp)} water (~{temp}°C), filled by hand")
        loads.append({
            "group": group,
            "name": K.GROUP_LABELS[group],
            "share_pct": round(merged[group] * 100),
            "program": program,
            "temperature": temperature,
            "spin_rpm": machine["spin_text"] if machine.get("spin_text") else (spin if spin else "use the spin tub"),
            "tips": tips,
        })

    notes = notes + ([machine["note"]] if machine.get("note") else [])
    return {"status": "ok", "loads": loads, "notes": notes,
            "summary": f"{len(loads)} load(s): " + ", ".join(l["name"] for l in loads)}


# --- Fridge -----------------------------------------------------------------------------
_KNOWN = {i for r in K.RECIPES for i in r["requires"] + r["optional"]}
# every spelling we know, as a tuple of normalised words -> canonical name
_INGREDIENTS = {tuple(textmatch.words(w)): name
                for w, name in [*K.ALIASES.items(), *((i, i) for i in _KNOWN | K.PANTRY)]}
_DESCRIPTORS = {w for d in K.DESCRIPTORS for w in textmatch.words(d)}


def _lookup_ingredient(typed):
    for alias, name in _INGREDIENTS.items():
        if len(alias) == len(typed) and textmatch.find(" ".join(alias), typed) == 0:
            return name
    return None


def normalise_ingredient(name):
    """'2 fresh Tomatoes' / 'الطماطم' / 'domates' -> 'tomato'. Unknown names come back as typed."""
    typed = textmatch.words(name)
    core = [w for w in typed if w not in _DESCRIPTORS and not w.isdigit()]
    return (_INGREDIENTS.get(tuple(typed)) or _lookup_ingredient(typed)
            or (_lookup_ingredient(core) if core else None) or name.strip().lower())


def suggest_recipes(device_type, ingredients, max_missing=1, limit=5):
    """Rank recipes by how many required ingredients are missing (fewer = better)."""
    have = {normalise_ingredient(i) for i in ingredients if i.strip()} | K.PANTRY
    ranked = []
    for r in K.RECIPES:
        missing = [i for i in r["requires"] if i not in have]
        if len(missing) > max_missing:
            continue
        bonus = [i for i in r["optional"] if i in have]
        used = [i for i in r["requires"] if i in have] + bonus
        ranked.append((len(missing), -len(used), -len(r["requires"]), r["minutes"], {
            "name": r["name"], "ready_to_cook": not missing, "missing": missing,
            "uses": used,
            "minutes": r["minutes"], "steps": r["steps"]}))
    ranked.sort(key=lambda t: t[:4])
    recipes = [t[4] for t in ranked[:limit]]
    unknown = sorted(have - _KNOWN - K.PANTRY)
    return {"status": "ok", "ingredients": sorted(have - K.PANTRY), "recipes": recipes,
            "notes": ["Not used in our recipes: " + ", ".join(unknown) + "."] if unknown else [],
            "storage_tips": K.FRIDGE_TIPS.get(device_type, []),
            "summary": (f"{sum(r['ready_to_cook'] for r in recipes)} recipe(s) ready to cook"
                        if recipes else "No recipe matches yet: try adding more ingredients.")}


# --- Oven -------------------------------------------------------------------------------
def match_food(text):
    """Free text (English/Arabic/Turkish) -> key in FOODS, or None."""
    return textmatch.best(text, K.FOODS, lambda key, alias:
                          2 if K.FOODS[key].get("dish") else 0 if alias in K.COOKING_WORDS else 1)


def _gas_mark(celsius):
    return min(K.GAS_MARKS, key=lambda m: abs(m[0] - celsius))[1]


def plan_oven(device_type, foods, weight_kg=None):
    """foods: list of free-text names. Returns one plan per recognised food."""
    ot = K.OVEN_TYPES[device_type]
    plans, unknown, notes = [], [], []
    for raw in foods:
        key = match_food(raw)
        if key is None:
            unknown.append(raw.strip())
            continue
        f = K.FOODS[key]
        if "per_kg" in f:
            if weight_kg and weight_kg > f["max_kg"]:
                return {"status": "error", "message":
                        f"{weight_kg:g} kg is too much for one batch of {key}: the limit is {f['max_kg']} kg. "
                        "Split it into smaller batches."}
            kg = weight_kg or f["default_kg"]
            base_minutes = f["fixed"] + f["per_kg"] * kg
            if not weight_kg:
                notes.append(f"No weight given for {key}: assumed {f['default_kg']} kg.")
        else:
            base_minutes = f["minutes"]
        temp = max(120, f["temp"] + ot["offset"])
        minutes = int(round(base_minutes * ot["time"] / 5.0) * 5) or 5
        plan = {
            "food": key, "temperature_c": temp, "temperature_f": round(temp * 9 / 5 + 32),
            "mode": ot["mode"] or ot.get("mode_names", {}).get(f["heat"], f["heat"]), "minutes": minutes,
            "rack": f["rack"], "preheat_minutes": f["preheat"], "tips": list(f["tips"]),
        }
        if device_type == "gas":
            plan["gas_mark"] = _gas_mark(temp)
        plans.append(plan)

    combined = None
    if len(plans) > 1:
        lo, hi = min(p["temperature_c"] for p in plans), max(p["temperature_c"] for p in plans)
        if hi - lo <= 20:
            slow = max(plans, key=lambda p: p["minutes"])
            combined = {"temperature_c": lo, "message":
                        f"You can cook these together at {lo}°C. Start the {slow['food']} first and add the quicker items "
                        "so everything finishes at the same time."}
        else:
            combined = {"temperature_c": None,
                        "message": "The temperatures are too different to cook together: cook the hotter item first, then the other."}

    if unknown:
        notes.append("Not recognised: " + ", ".join(unknown) + ". Supported: " + ", ".join(K.FOODS) + ".")
    notes += ot["tips"] if plans else []
    if not plans:
        return {"status": "error", "message": notes[0] if notes else "No food given."}
    return {"status": "ok", "plans": plans, "combined": combined, "notes": notes,
            "summary": ", ".join(f"{p['food']}: {p['temperature_c']}°C / {p['minutes']} min" for p in plans)}


# --- Wardrobe ---------------------------------------------------------------------------
def parse_clothing(text):
    """'white shirt' / 'قميص ابيض' -> {"name","type","cat","colour",...} or None."""
    kind = textmatch.best(text, K.CLOTHES)
    if kind is None:
        return None
    typed = textmatch.words(text)
    colour = next((name for name, words in K.COLOURS.items() if any(textmatch.find(w, typed) >= 0 for w in words)), None)
    return {"name": text.strip(), "type": kind, "colour": colour, **K.CLOTHES[kind]}


def _is_neutral(item):
    return item["colour"] is None or item["colour"] in K.NEUTRALS or (item["type"] == "jeans" and item["colour"] == "blue")


def _outfit_score(parts, temp, rain, occasion):
    body = [p for p in parts if p["cat"] != "shoes"]
    target = min(10, max(1, 3 + (25 - temp) / 3.5))
    score = -2 * abs(sum(p["warmth"] for p in body) - target)
    for p in parts:
        score -= 2 * abs(p["formality"] - K.OCCASION_TARGET[occasion])
        if occasion == "sport":
            score += 3 if p.get("sport") else -2
        if rain:
            score += 4 if p.get("waterproof") else 0
            score -= 10 if p.get("open") else 0
    colours = {p["colour"] for p in parts if not _is_neutral(p)}
    score -= 3 * max(0, len(colours) - 1)
    return score


def plan_outfit(items, temp_c, rain=False, occasion="daily"):
    """items: list of free-text clothes. Picks the best top+bottom (or dress), shoes and layer."""
    parsed = [parse_clothing(i) for i in items if i.strip()]
    unknown = [i for i, p in zip([x for x in items if x.strip()], parsed) if p is None]
    parsed = [p for p in parsed if p]
    by = {c: [p for p in parsed if p["cat"] == c] for c in ("top", "bottom", "dress", "outer", "shoes", "scarf")}
    base_options = [(t, b) for t in by["top"] for b in by["bottom"]] + [(d,) for d in by["dress"]]
    if not base_options:
        return {"status": "error", "message": "I need at least a top and a bottom (or a dress). Not recognised: "
                + (", ".join(unknown) or "nothing")}
    need_outer = temp_c < 18 or rain
    outers = by["outer"] + ([None] if not need_outer else [])
    shoes = by["shoes"] or [None]
    best = max(itertools.product(base_options, outers or [None], shoes),
               key=lambda c: _outfit_score([*c[0], *([c[1]] if c[1] else []), *([c[2]] if c[2] else [])],
                                           temp_c, rain, occasion))
    base, outer, shoe = best
    parts = [*base, *([outer] if outer else []), *([shoe] if shoe else [])]
    # a hijab always goes with the outfit, a winter scarf only when it is cold: pick the best matching colour
    for kind in ("hijab", "winter scarf"):
        options = [s for s in by["scarf"] if s["type"] == kind and (temp_c < 15 or not s.get("cold_only"))]
        if options:
            parts.append(max(options, key=lambda s: _outfit_score([*parts, s], temp_c, rain, occasion)))

    warnings = []
    if need_outer and outer is None:
        warnings.append("It's cold or rainy and you have no jacket/coat in the list: take one.")
    if rain and not any(p.get("waterproof") for p in parts):
        warnings.append("Nothing waterproof in this outfit: take an umbrella.")
    if shoe is None:
        warnings.append("No shoes in your list.")
    if temp_c >= 32:
        warnings.append("Very hot: prefer light colours and loose fabrics, and drink water.")
    return {"status": "ok",
            "outfit": [{"category": p["cat"], "item": p["name"]} for p in parts],
            "warnings": warnings, "not_recognised": unknown,
            "summary": " + ".join(p["name"] for p in parts)}


# --- Plants -----------------------------------------------------------------------------
def match_plant(text):
    return textmatch.best(text, K.PLANTS)


def plan_plant(device_type, species, soil="moist", symptom="none"):
    key = match_plant(species) if species else None
    info = K.PLANTS.get(key)
    factor = 0.75 if device_type == "outdoor" else 1.0
    days = max(1, math.floor((info["days"] if info else 7) * factor))
    succulent = bool(info and info.get("succulent")) or device_type == "succulent"
    notes = []
    if soil == "dry":
        action = "Water now: pour slowly until water drains from the bottom, then empty the saucer."
    elif soil == "wet":
        action = ("Don't water. Wait until the soil is completely dry." if succulent
                  else "Don't water yet. Wait until the top 2-3 cm of soil is dry.")
    else:
        action = f"Not yet. Check the soil again in {max(1, days // 2)} day(s)."
    if succulent and soil == "dry":
        notes.append("Succulents prefer a deep soak followed by a long dry spell.")
    if device_type == "outdoor":
        notes.append("Water early morning or evening to reduce evaporation.")
    if symptom in K.SYMPTOM_ADVICE:
        adv = K.SYMPTOM_ADVICE[symptom]
        notes.append(adv.get(soil) or adv.get("any") or adv["moist"])
    if not info:
        notes.append("Species not recognised: using a general schedule. Tell me the plant name for specific advice.")
    return {"status": "ok", "plant": key or species or "unknown plant", "water_now": soil == "dry", "action": action,
            "water_every_days": days, "light": info["light"] if info else "Bright indirect light (general advice)",
            "notes": notes, "summary": f"{key or 'Plant'}: {action}"}
