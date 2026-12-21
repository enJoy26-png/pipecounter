
from pathlib import Path
from datetime import datetime
from uuid import uuid4
from image_utils import encode_image
import json

STORAGE_DIR = Path(__file__).parent / "storage"


def save_detection(file_bytes, filename, original_image, result):

    now = datetime.now().astimezone()

    request_id = (
        now.strftime("%H-%M-%S")
        + "_"
        + uuid4().hex[:8]
    )

    output_dir = (
        STORAGE_DIR
        / now.strftime("%Y-%m-%d")
        / request_id
    )

    output_dir.mkdir(parents=True, exist_ok=False)

    # Определяем расширение исходного файла
    extension = Path(filename).suffix.lower()

    supported = {
        ".jpg", ".jpeg", ".png", ".heic",
        ".heif", ".webp", ".bmp",
        ".tiff", ".tif", ".avif"
    }

    if extension not in supported:
        extension = ".bin"

    # Сохраняем оригинальный файл без изменений
    original_path = output_dir / f"source{extension}"
    original_path.write_bytes(file_bytes)

    # Сохраняем универсальную JPEG-версию
    (output_dir / "original.jpg").write_bytes(
        encode_image(original_image)
    )

    # Сохраняем обработанное изображение
    (output_dir / "result.jpg").write_bytes(
        encode_image(result["image"])
    )

    # Сохраняем статистику
    metadata = {
        "id": request_id,
        "timestamp": now.isoformat(),
        "original_filename": filename,
        "count": result["count"],
        "processing_time": result["time"],
        "classes": result["classes"],
        "detections": result["detections"],
        "image_width": original_image.shape[1],
        "image_height": original_image.shape[0],
        "raw_count": result["raw_count"],
        "duplicate_count": result["duplicate_count"],
        "duplicates": result["duplicates"],
        "config": result["config"],
    }

    with open(
        output_dir / "metadata.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            metadata,
            file,
            ensure_ascii=False,
            indent=4
        )

    print(f"Archived: {output_dir}")

    return request_id
