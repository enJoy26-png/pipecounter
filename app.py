from flask import Flask, render_template, request, jsonify
from PIL import UnidentifiedImageError, Image
from detector import detect_pipes
from image_utils import decode_image, encode_image
import base64
from storage import save_detection

app = Flask(__name__)

# Максимальный размер загружаемого файла — 50 МБ
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/detect")
def detect():

    if "image" not in request.files:
        return jsonify({"error": "Фотография не передана"}), 400

    file = request.files["image"]

    if not file.filename:
        return jsonify({"error": "Файл не выбран"}), 400

    try:
        file_bytes = file.read()

        image = decode_image(file_bytes)

        result = detect_pipes(image)

        request_id = save_detection(
            file_bytes=file_bytes,
            filename=file.filename,
            original_image=image,
            result=result,
        )
        # Кодируем обработанное изображение
        image_bytes = encode_image(result["image"])

        image_base64 = base64.b64encode(image_bytes).decode("utf-8")

        print(
            f"File: {file.filename} | "
            f"Raw: {result['raw_count']} | "
            f"Duplicates: {result['duplicate_count']} | "
            f"Final: {result['count']} | "
            f"Time: {result['time']} s"
        )

        return jsonify(
            {
                "id": request_id,
                "count": result["count"],
                "time": result["time"],
                "classes": result["classes"],
                "detections": result["detections"],
                "image": image_base64,
                "raw_count": result["raw_count"],
                "duplicate_count": result["duplicate_count"],
                "config": result["config"],
            }
        )

    except (UnidentifiedImageError, Image.DecompressionBombError, ValueError, OSError):
        return jsonify({"error": "Не удалось прочитать фотографию"}), 400

    except Exception:
        app.logger.exception("Detection failed")

        return jsonify({"error": "Ошибка обработки фотографии"}), 500


@app.errorhandler(413)
def file_too_large(error):
    return jsonify({"error": "Размер фотографии превышает 50 МБ"}), 413


if __name__ == "__main__":

    app.run(host="0.0.0.0", port=5000, debug=False)
