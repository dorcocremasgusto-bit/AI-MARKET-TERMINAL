
import os
import uuid
from PIL import Image
from flask import (
    Flask, render_template, request,
    jsonify
)

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024

UPLOAD_FOLDER = "/tmp/market_uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():

    if "chart" not in request.files:
        return jsonify({"error": "No image uploaded"}), 400

    file = request.files["chart"]

    if not file.filename:
        return jsonify({"error": "Select an image"}), 400

    extension = file.filename.rsplit(".", 1)[-1].lower()

    if extension not in ALLOWED_EXTENSIONS:
        return jsonify({"error": "Invalid image format"}), 400

    filename = str(uuid.uuid4()) + "." + extension
    filepath = os.path.join(UPLOAD_FOLDER, filename)

    try:
        file.save(filepath)

        with Image.open(filepath) as image:
            image = image.convert("RGB")

            width, height = image.size
            pixels = list(image.resize((200, 200)).getdata())

            red = 0
            green = 0
            blue = 0

            for r, g, b in pixels:

                if r > 130 and r > g * 1.25 and r > b * 1.15:
                    red += 1

                elif g > 100 and g > r * 1.2 and g > b * 1.1:
                    green += 1

                elif b > 100 and b > r * 1.15 and b > g * 1.05:
                    blue += 1

            total = len(pixels)

            result = {
                "status": "ANALYSIS COMPLETE",
                "market": "EUR/USD",
                "timeframe": "3s",
                "image_width": width,
                "image_height": height,
                "red_pixels": round(red / total * 100, 2),
                "green_pixels": round(green / total * 100, 2),
                "blue_pixels": round(blue / total * 100, 2),
                "interpretation": (
                    "Visual inspection only. "
                    "Colors do not establish market direction."
                )
            }

        return jsonify(result)

    except Exception:
        return jsonify({"error": "Unable to analyze image"}), 500

    finally:
        if os.path.exists(filepath):
            os.remove(filepath)


@app.errorhandler(413)
def too_large(error):
    return jsonify({"error": "Image must be under 8 MB"}), 413


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
