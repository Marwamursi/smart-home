import os

from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import HTTPException

from smarthome import appliances  # noqa: F401  (importing registers the appliances)
from smarthome import base, i18n

MAX_TEXT = 500  # characters per typed field

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 15 * 1024 * 1024  # one phone photo fits easily


def _error(message, code):
    return jsonify({"status": "error", "message": message}), code


@app.errorhandler(413)
def too_large(_):
    return _error("The photo is too large (15 MB maximum).", 413)


@app.errorhandler(Exception)
def unexpected(e):
    """The page always expects JSON, also when something breaks."""
    if isinstance(e, HTTPException):
        return e
    app.logger.exception("unhandled error")
    return _error("Something went wrong on the server.", 500)


@app.get("/")
def index():
    return render_template("index.html")


def _lang(value):
    return value if value in i18n.LANGS else "en"


@app.get("/api/appliances")
def list_appliances():
    lang = _lang(request.args.get("lang", "en"))
    return jsonify(i18n.translate_catalogue(base.all_described(), lang))


@app.post("/api/translate")
def translate_result():
    """Translate a result the browser already has (used when the user switches language)."""
    request.max_content_length = 200_000
    body = request.get_json(silent=True)
    if not isinstance(body, dict) or not isinstance(body.get("result"), (dict, list)):
        return jsonify({"error": "result required"}), 400
    return jsonify(i18n.translate(body["result"], _lang(body.get("lang", "en"))))


@app.post("/api/analyze/<appliance_id>")
def analyze(appliance_id):
    appliance = base.get(appliance_id)
    if appliance is None:
        return jsonify({"error": f"unknown appliance '{appliance_id}'"}), 404
    device_type = request.form.get("device_type", "")
    if device_type not in appliance.types:
        return jsonify({"error": "unknown device_type", "valid": list(appliance.types)}), 400
    if any(len(v) > MAX_TEXT for v in request.form.values()):
        return _error("The text is too long (500 characters maximum).", 400)
    image = request.files.get("image")
    image_bytes = image.read() if image else None
    return jsonify(appliance.analyze(device_type, request.form.to_dict(), image_bytes))


if __name__ == "__main__":
    # FLASK_DEBUG=1 turns on auto-reload and the debugger: only for development on your own machine.
    app.run(host=os.environ.get("HOST", "127.0.0.1"), port=int(os.environ.get("PORT", 5000)),
            debug=os.environ.get("FLASK_DEBUG") == "1")
