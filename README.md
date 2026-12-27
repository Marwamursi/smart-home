# Smart Home

A web app that recommends how to use home appliances from a photo and/or a few inputs.
The user picks the **appliance**, then its **type** (e.g. front-load vs top-load washer,
fan vs gas oven), and the system returns a tailored recommendation.

| Appliance | Input | Output |
|---|---|---|
| Washing machine (5 types) | photo of clothes, fabric, dirtiness | loads split by colour, program name for that machine type, temperature, spin |
| Refrigerator (6 types) | photo or typed ingredients | recipes ranked by what you have/miss, storage tips for the fridge type |
| Oven (6 types) | food (typed or photo), weight | temperature (°C/°F/gas mark), heating mode, time, rack, preheat, tips |
| Wardrobe (3 occasions) | photo or typed clothes, temperature, rain | best outfit + warnings |
| Plants (3 types) | photo or name, soil state, symptom | water now or not, schedule, diagnosis |

## Languages and camera
* **3 languages:** English, Arabic (right-to-left) and Turkish. Switch from the buttons at the top; the choice is remembered.
  Inputs can be typed in any of the three languages (e.g. `beyaz gömlek`, `قميص ابيض`, `chicken`).
  The interface text lives in `static/ui-text.js`; everything the engines say is translated by `smarthome/i18n.py`
  (a test checks that every sentence the engines can produce has an Arabic and a Turkish translation).
* **Take a photo from the page:** the *Take photo* button opens the live camera (flip front/back, capture).
  Browsers only allow this on `localhost` or HTTPS; on plain `http://<ip>` on a phone it falls back to the phone's camera app.

## Interface
The appliances are drawn standing in one room (`static/anim.js`); the chosen one is painted and "works" while the answer is
prepared (drum turns, door opens, oven lights up). Laundry results use the wash-tub symbol from care labels and oven results a
thermostat knob. Colours are variables at the top of `static/style.css`. Dark mode and *prefers-reduced-motion* are respected.

## How it works

```
photo / text -> Perception (vision.py) -> Knowledge (knowledge.py) -> Decision (engines.py) -> Web UI
```

* `smarthome/vision.py`: perception.
  * Laundry colours: **OpenCV + K-Means clustering + HSV rules** (runs offline), after leaving out the light surface under the clothes.
  * Food, clothes, plants: a **vision-language model** via API (needs `ANTHROPIC_API_KEY`).
    Without a key the system falls back to typed input and says so.
* `smarthome/knowledge.py`: pure data (fabrics, recipes, oven profiles, plant care).
* `smarthome/textmatch.py`: matches typed words in the three languages against the alias lists (whole words, not substrings).
* `smarthome/engines.py`: rule-based decision logic, one function per appliance.
* `smarthome/base.py` + `appliances.py`: registry. Each appliance is a plugin.

### Add a new appliance
```python
@register
class Dishwasher(Appliance):
    id = "dishwasher"; name = "Dishwasher"
    types = {"standard": "Standard", "compact": "Compact"}
    fields = [...]            # extra inputs shown in the UI
    def analyze(self, device_type, data, image=None): ...
```
It appears in the UI automatically.

## Run
```
pip install -r requirements.txt
export ANTHROPIC_API_KEY=...    # optional: enables photo recognition of food/clothes/plants
python app.py                    # open http://127.0.0.1:5000
pytest                           # 127 tests
```

### Settings (environment variables)
| Variable | Default | Meaning |
|---|---|---|
| `ANTHROPIC_API_KEY` | none | enables photo recognition of food, clothes and plants |
| `SMARTHOME_MODEL` | set in `vision.py` | vision model |
| `HOST`, `PORT` | `127.0.0.1`, `5000` | where the server listens |
| `FLASK_DEBUG` | off | `1` = auto-reload and debugger, for development only |

### Put it online
`python app.py` is a development server. For a public site use a production server behind HTTPS (the live camera needs it), e.g.
`pip install waitress` then `waitress-serve --port=8000 app:app`.
There is no login or rate limit: with an API key set, every visitor's photo is billed to that key, so add a limit first.

## Limitations (be honest in the report)
* A light sheet or table around the clothes is left out of the laundry count, and printed fabric counts as coloured. Dark or strongly patterned surfaces are still counted, so a plain light one works best.
* Light grey, cream and beige clothes look the same as white in shade or warm light, so they count as white. Whites in deep shade can still be read as dark.
* Recommendations are general guidelines: always follow the care label and your appliance manual.
* Program names differ between brands; we map them per machine *type*, not per brand.
* Photo recognition of food/clothes/plants depends on the external vision model.
* Recipes (32), oven profiles (21) and plants (23) are hand-written tables, easy to extend.
