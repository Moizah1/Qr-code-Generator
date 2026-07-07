import base64
import io

import qrcode
import qrcode.constants
from flask import Flask, jsonify, render_template, request
from PIL import Image

app = Flask(__name__)

ERROR_LEVELS = {
    "L": qrcode.constants.ERROR_CORRECT_L,
    "M": qrcode.constants.ERROR_CORRECT_M,
    "Q": qrcode.constants.ERROR_CORRECT_Q,
    "H": qrcode.constants.ERROR_CORRECT_H,
}


def build_qr_image(data, fill_color, back_color, error_level, has_logo):
    # Logos cover part of the code, so force the highest error
    # correction tier when one is present, regardless of what was requested.
    level = "H" if has_logo else error_level
    qr = qrcode.QRCode(
        version=None,
        error_correction=ERROR_LEVELS.get(level, qrcode.constants.ERROR_CORRECT_M),
        box_size=10,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color=fill_color, back_color=back_color).convert("RGB")
    return img, qr.modules_count


def paste_logo(base_img, logo_bytes):
    logo = Image.open(io.BytesIO(logo_bytes)).convert("RGBA")
    base_w, base_h = base_img.size
    target = base_w // 4
    ratio = target / logo.width
    logo = logo.resize((target, int(logo.height * ratio)))

    # White pad behind the logo so it stays scannable against any fill color
    pad = 16
    plate = Image.new(
        "RGBA", (logo.width + pad * 2, logo.height + pad * 2), (255, 255, 255, 255)
    )
    plate.paste(logo, (pad, pad), logo)

    pos = ((base_w - plate.width) // 2, (base_h - plate.height) // 2)
    base_img = base_img.convert("RGBA")
    base_img.paste(plate, pos, plate)
    return base_img.convert("RGB")


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/generate", methods=["POST"])
def generate():
    data = request.form.get("data", "").strip()
    if not data:
        return jsonify({"error": "Enter some text or a URL first."}), 400

    fill_color = request.form.get("fill_color", "#000000")
    back_color = request.form.get("back_color", "#ffffff")
    error_level = request.form.get("error_level", "M")
    logo_file = request.files.get("logo")
    has_logo = bool(logo_file and logo_file.filename)

    try:
        img, modules = build_qr_image(data, fill_color, back_color, error_level, has_logo)
        if has_logo:
            img = paste_logo(img, logo_file.read())
    except Exception as exc:  # noqa: BLE001
        return jsonify({"error": f"Could not generate QR code: {exc}"}), 400

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    encoded = base64.b64encode(buf.getvalue()).decode("ascii")

    return jsonify(
        {
            "image": f"data:image/png;base64,{encoded}",
            "modules": modules,
            "size_px": img.size[0],
        }
    )


if __name__ == "__main__":
    app.run(debug=True, port=5000)
