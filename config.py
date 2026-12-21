
import json
from pathlib import Path
from threading import Lock


CONFIG_PATH = Path(__file__).parent / "config.json"

DEFAULT_CONFIG = {
    "confidence": 0.25,
    "image_size": 640,
    "iou": 0.5,
    "max_detections": 2000,
    "duplicate_filter": True,
    "duplicate_threshold": 1.0
}

_last_config = DEFAULT_CONFIG.copy()
_config_lock = Lock()


def validate_config(config):

    for key in ("confidence", "iou"):
        value = config[key]

        if type(value) not in (int, float):
            raise ValueError(f"Invalid type: {key}")

        if not 0.01 <= value <= 1.0:
            raise ValueError(f"Invalid value: {key}")

    size = config["image_size"]

    if type(size) is not int:
        raise ValueError("image_size must be integer")

    if not 320 <= size <= 3840 or size % 32 != 0:
        raise ValueError(
        "image_size must be 320-3840 and divisible by 32"
        )

    maximum = config["max_detections"]

    if type(maximum) is not int or not 1 <= maximum <= 5000:
        raise ValueError("Invalid max_detections")

    if type(config["duplicate_filter"]) is not bool:
        raise ValueError("Invalid duplicate_filter")

    threshold = config["duplicate_threshold"]

    if type(threshold) not in (int, float):
        raise ValueError("Invalid duplicate_threshold type")

    if not 0.1 <= threshold <= 3.0:
        raise ValueError("Invalid duplicate_threshold")


def load_config():

    global _last_config

    with _config_lock:

        try:

            with open(CONFIG_PATH, "r", encoding="utf-8") as file:
                loaded = json.load(file)

            if not isinstance(loaded, dict):
                raise ValueError("Config must be a JSON object")

            config = DEFAULT_CONFIG.copy()
            config.update(loaded)

            validate_config(config)

            if config != _last_config:
                print(f"[CONFIG] Updated: {config}")

            _last_config = config.copy()

        except (OSError, ValueError, TypeError) as error:

            print(f"[CONFIG] Error: {error}")
            print("[CONFIG] Using last valid configuration")

        return _last_config.copy()
