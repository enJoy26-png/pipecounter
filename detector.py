
from ultralytics import YOLO
from pathlib import Path
from threading import Lock
from collections import Counter

from config import load_config

import cv2
import time
import math


MODEL_PATH = Path(__file__).parent / "final_weights.pt"

GREEN = (0, 255, 0)
RED = (0, 0, 255)


print("Loading PipesCounting model...")
model = YOLO(str(MODEL_PATH))
print("Model loaded!")

model_lock = Lock()


def is_duplicate(first, second, threshold):

    x1, y1 = first["center"]
    x2, y2 = second["center"]

    distance = math.hypot(
        x1 - x2,
        y1 - y2
    )

    limit = (
        first["radius"] + second["radius"]
    ) * threshold

    return distance <= limit


def remove_duplicates(detections, threshold):

    sorted_detections = sorted(
        detections,
        key=lambda item: item["confidence"],
        reverse=True
    )

    accepted = []
    rejected = []

    for detection in sorted_detections:

        duplicate = any(
            is_duplicate(
                detection,
                existing,
                threshold
            )
            for existing in accepted
        )

        if duplicate:
            rejected.append(detection)
        else:
            accepted.append(detection)

    return accepted, rejected


def detect_pipes(image):

    start_time = time.perf_counter()

    # Загружаем актуальные настройки
    config = load_config()

    print(
        f"[DETECT] "
        f"Size: {config['image_size']} | "
        f"Conf: {config['confidence']} | "
        f"IoU: {config['iou']}"
    )

    with model_lock:

        results = model.predict(
            source=image,
            imgsz=config["image_size"],
            conf=config["confidence"],
            iou=config["iou"],
            max_det=config["max_detections"],
            save=False,
            show=False,
            verbose=False
        )

    result = results[0]

    output_image = result.orig_img.copy()

    raw_detections = []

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

    # Фильтрация дубликатов
    if config["duplicate_filter"]:

        detections, duplicates = remove_duplicates(
            raw_detections,
            config["duplicate_threshold"]
        )

    else:

        detections = raw_detections
        duplicates = []

    counts = Counter()

    # Красные окружности — дубликаты
    for detection in duplicates:

        cx, cy = detection["center"]

        cv2.circle(
            output_image,
            (cx, cy),
            detection["radius"] + 3,
            RED,
            2
        )

    # Зелёные точки — учтённые трубы
    for detection in detections:

        cx, cy = detection["center"]

        cv2.circle(
            output_image,
            (cx, cy),
            detection["radius"],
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
        "time": round(elapsed, 3),
        "config": config
    }
