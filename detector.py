
from ultralytics import YOLO
from pathlib import Path
from threading import Lock
from collections import Counter

import cv2
import time
import math


MODEL_PATH = Path(__file__).parent / "final_weights.pt"

CONFIDENCE = 0.25
IMAGE_SIZE = 640
IOU = 0.5
MAX_DETECTIONS = 2000

# Настройки устранения дубликатов
DUPLICATE_FILTER = True
DUPLICATE_THRESHOLD = 1.0

# Цвета в формате BGR
GREEN = (0, 255, 0)
RED = (0, 0, 255)


print("Loading PipesCounting model...")
model = YOLO(str(MODEL_PATH))
print("Model loaded!")

model_lock = Lock()


def is_duplicate(first, second):

    x1, y1 = first["center"]
    x2, y2 = second["center"]

    distance = math.hypot(
        x1 - x2,
        y1 - y2
    )

    threshold = (
        first["radius"] + second["radius"]
    ) * DUPLICATE_THRESHOLD

    return distance <= threshold


def remove_duplicates(detections):

    sorted_detections = sorted(
        detections,
        key=lambda item: item["confidence"],
        reverse=True
    )

    accepted = []
    rejected = []

    for detection in sorted_detections:

        duplicate = any(
            is_duplicate(detection, existing)
            for existing in accepted
        )

        if duplicate:
            rejected.append(detection)
        else:
            accepted.append(detection)

    return accepted, rejected


def detect_pipes(image):

    start_time = time.perf_counter()

    with model_lock:

        results = model.predict(
            source=image,
            imgsz=IMAGE_SIZE,
            conf=CONFIDENCE,
            iou=IOU,
            max_det=MAX_DETECTIONS,
            save=False,
            show=False,
            verbose=False
        )

    result = results[0]

    output_image = result.orig_img.copy()

    raw_detections = []

    # Получаем все обнаружения нейросети
    for box in result.boxes:

        x1, y1, x2, y2 = box.xyxy[0].tolist()

        class_id = int(box.cls.item())
        confidence = float(box.conf.item())

        width = x2 - x1
        height = y2 - y1

        cx = int((x1 + x2) / 2)
        cy = int((y1 + y2) / 2)

        radius = max(
            2,
            int(min(width, height) * 0.15)
        )

        raw_detections.append({
            "class_id": class_id,
            "confidence": confidence,
            "center": [cx, cy],
            "bbox": [x1, y1, x2, y2],
            "radius": radius
        })

    # Устраняем повторные обнаружения
    if DUPLICATE_FILTER:

        detections, duplicates = remove_duplicates(
            raw_detections
        )

    else:

        detections = raw_detections
        duplicates = []

    counts = Counter()

    # Отображаем отброшенные дубликаты
    for detection in duplicates:

        cx, cy = detection["center"]

        radius = detection["radius"]

        cv2.circle(
            output_image,
            (cx, cy),
            radius + 3,
            RED,
            2
        )

    # Отображаем учтённые трубы
    for detection in detections:

        cx, cy = detection["center"]

        radius = detection["radius"]

        cv2.circle(
            output_image,
            (cx, cy),
            radius,
            GREEN,
            -1
        )

        counts[detection["class_id"]] += 1

    elapsed = time.perf_counter() - start_time

    return {
        "count": len(detections),
        "raw_count": len(raw_detections),
        "duplicate_count": len(duplicates),
        "image": output_image,
        "detections": detections,
        "duplicates": duplicates,
        "classes": dict(counts),
        "time": round(elapsed, 3)
    }
