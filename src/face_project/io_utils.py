from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png"}


def load_encodings_file(encodings_path: str | Path, name_path: str | Path):
    """Load serialized face encodings and display names from JSON files."""
    import numpy as np

    encodings_path = Path(encodings_path)
    name_path = Path(name_path)

    with encodings_path.open("r", encoding="utf-8") as encodings_file:
        encodings_data = json.load(encodings_file)
    with name_path.open("r", encoding="utf-8") as names_file:
        known_names = json.load(names_file)

    known_face_encodings: list[list[np.ndarray]] = []
    for person_encodings in encodings_data:
        known_face_encodings.append([np.array(encoding, dtype=np.float64) for encoding in person_encodings])

    return known_face_encodings, known_names


def save_encodings_file(
    known_face_encodings,
    known_names: list[str],
    output_dir: str | Path,
) -> tuple[Path, Path]:
    """Write face encodings and names into the legacy JSON pair used by the project."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    encodings_payload: list[list[list[float]]] = []
    for person_encodings in known_face_encodings:
        encodings_payload.append([encoding.tolist() for encoding in person_encodings])

    encodings_path = output_dir / "known_encodings.json"
    names_path = output_dir / "known_names.json"

    with encodings_path.open("w", encoding="utf-8") as encodings_file:
        json.dump(encodings_payload, encodings_file)
    with names_path.open("w", encoding="utf-8") as names_file:
        json.dump(known_names, names_file)

    return encodings_path, names_path


def iter_people_images(faces_dir: str | Path) -> Iterable[tuple[str, list[Path]]]:
    """Yield each person's directory name plus the supported image files inside it."""
    faces_dir = Path(faces_dir)

    for person_dir in sorted(path for path in faces_dir.iterdir() if path.is_dir() and not path.name.startswith(".")):
        image_paths = sorted(
            path for path in person_dir.iterdir() if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES
        )
        if image_paths:
            yield person_dir.name, image_paths


def draw_waiting_image(frame, title: str = "Need Temperature", subtitle: str = "Hold still") -> "np.ndarray":
    """Overlay a simple waiting state while the serial temperature sensor is being read."""
    import cv2

    height, width = frame.shape[:2]
    blurred = cv2.GaussianBlur(frame, (51, 51), 0)

    overlay = blurred.copy()
    box_width = min(width - 40, max(420, width // 2))
    box_height = min(height - 40, max(160, height // 3))
    left = max(20, (width - box_width) // 2)
    top = max(20, (height - box_height) // 2)
    right = left + box_width
    bottom = top + box_height

    cv2.rectangle(overlay, (left, top), (right, bottom), (32, 45, 72), -1)
    cv2.addWeighted(overlay, 0.8, blurred, 0.2, 0, blurred)

    cv2.putText(
        blurred,
        title,
        (left + 24, top + box_height // 2 - 12),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.0,
        (240, 242, 246),
        2,
        cv2.LINE_AA,
    )
    cv2.putText(
        blurred,
        subtitle,
        (left + 24, top + box_height // 2 + 32),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (211, 214, 219),
        2,
        cv2.LINE_AA,
    )

    return blurred
