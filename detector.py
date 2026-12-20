
from ultralytics import YOLO
from pathlib import Path
from threading import Lock
from collections import Counter
import cv2
import time

MODEL_PATH = Path(__file__).parent / "final_weights.pt"

CONFIDENCE = 0.25
IMAGE_SIZE = 640
IOU = 0.5
MAX_DETECTIONS = 2000

print("Loading PipesCounting model...")

model = YOLO(str(MODEL_PATH))
model_lock = Lock()

print("Model loaded!")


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

    detections = []
    counts = Counter()

    for box in result.boxes:

        x1, y1, x2, y2 = box.xyxy[0].tolist()

        class_id = int(box.cls[0])
        confidence = float(box.conf[0])

        cx = int((x1 + x2) / 2)
        cy = int((y1 + y2) / 2)

        radius = max(
            2,
            int(min(x2 - x1, y2 - y1) * 0.15)
        )

        cv2.circle(
            output_image,
            (cx, cy),
            radius,
            (0, 255, 0),
            -1
        )

        counts[class_id] += 1

        detections.append({
            "class_id": class_id,
            "confidence": confidence,
            "center": [cx, cy],
            "bbox": [x1, y1, x2, y2]
        })

    elapsed = time.perf_counter() - start_time

    return {
        "count": len(detections),
        "image": output_image,
        "detections": detections,
        "classes": dict(counts),
        "time": round(elapsed, 3)
    }
