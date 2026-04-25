from __future__ import annotations

import time
from dataclasses import dataclass, field


@dataclass
class DetectedFace:
    top: int
    right: int
    bottom: int
    left: int
    name: str
    distance: float | None = None

    @property
    def area(self) -> int:
        return max(0, self.right - self.left) * max(0, self.bottom - self.top)

    @property
    def color(self) -> tuple[int, int, int]:
        return (0, 255, 0) if self.name != "Unknown" else (0, 0, 255)


@dataclass
class RecognitionState:
    joints: int = 30
    seen_names: set[str] = field(default_factory=lambda: {"Unknown"})
    history: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.joints <= 0:
            raise ValueError("joints must be greater than 0")
        if not self.history:
            self.history = ["Unknown"] * self.joints

    def update(self, detected_name: str | None) -> str | None:
        name = detected_name or "Unknown"
        self.history = self.history[1:] + [name]

        if len(set(self.history)) == 1 and name != "Unknown" and name not in self.seen_names:
            self.seen_names.add(name)
            return name
        return None

    def reset_window(self) -> None:
        self.history = ["Unknown"] * self.joints


def match_face_encoding(
    face_encoding,
    known_face_encodings,
    known_face_names: list[str],
    tolerance: float,
) -> tuple[str, float | None]:
    import face_recognition
    import numpy as np

    if not known_face_encodings:
        return "Unknown", None

    best_distance = float("inf")
    best_name = "Unknown"
    best_match = False

    for person_name, person_encodings in zip(known_face_names, known_face_encodings):
        if not person_encodings:
            continue

        matches = face_recognition.compare_faces(person_encodings, face_encoding, tolerance=tolerance)
        distances = face_recognition.face_distance(person_encodings, face_encoding)
        person_distance = float(np.min(distances))

        if person_distance < best_distance:
            best_distance = person_distance
            best_name = person_name
            best_match = any(matches)

    if best_distance == float("inf") or not best_match:
        return "Unknown", None

    return best_name, best_distance


def detect_faces_in_frame(
    frame,
    known_face_encodings,
    known_face_names: list[str],
    resize: float = 0.25,
    tolerance: float = 0.4,
    detection_model: str = "hog",
    encoding_model: str = "small",
) -> list[DetectedFace]:
    import cv2
    import face_recognition
    import numpy as np

    small_frame = cv2.resize(frame, (0, 0), fx=resize, fy=resize)
    rgb_small_frame = np.ascontiguousarray(small_frame[:, :, ::-1])

    face_locations = face_recognition.face_locations(rgb_small_frame, model=detection_model)
    face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations, model=encoding_model)

    detected_faces: list[DetectedFace] = []
    for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
        name, distance = match_face_encoding(face_encoding, known_face_encodings, known_face_names, tolerance)
        detected_faces.append(
            DetectedFace(
                top=int(top / resize),
                right=int(right / resize),
                bottom=int(bottom / resize),
                left=int(left / resize),
                name=name,
                distance=distance,
            )
        )

    return detected_faces


def select_largest_face(detected_faces: list[DetectedFace]) -> DetectedFace | None:
    if not detected_faces:
        return None
    return max(detected_faces, key=lambda face: face.area)


def annotate_face(frame, detected_face: DetectedFace) -> None:
    import cv2

    cv2.rectangle(frame, (detected_face.left, detected_face.top), (detected_face.right, detected_face.bottom), detected_face.color, 2)
    cv2.rectangle(
        frame,
        (detected_face.left, detected_face.bottom - 35),
        (detected_face.right, detected_face.bottom),
        detected_face.color,
        cv2.FILLED,
    )
    cv2.putText(
        frame,
        detected_face.name,
        (detected_face.left + 6, detected_face.bottom - 6),
        cv2.FONT_HERSHEY_DUPLEX,
        1.0,
        (255, 255, 255),
        1,
    )


def now_timestamp() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
