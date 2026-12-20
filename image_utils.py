
from PIL import Image, ImageOps
from pillow_heif import register_heif_opener
from io import BytesIO
import numpy as np
import cv2

register_heif_opener()

MAX_PIXELS = 50_000_000


def decode_image(file_bytes):

    with Image.open(BytesIO(file_bytes)) as image:

        if image.width * image.height > MAX_PIXELS:
            raise ValueError("Image resolution is too large")

        # Исправляем ориентацию фотографии
        image = ImageOps.exif_transpose(image)

        # Приводим изображение к RGB
        image = image.convert("RGB")

        image_array = np.array(image)

    # OpenCV и Ultralytics используют BGR
    return cv2.cvtColor(
        image_array,
        cv2.COLOR_RGB2BGR
    )


def encode_image(image):

    success, buffer = cv2.imencode(
        ".jpg",
        image,
        [cv2.IMWRITE_JPEG_QUALITY, 95]
    )

    if not success:
        raise ValueError("Failed to encode image")

    return buffer.tobytes()
