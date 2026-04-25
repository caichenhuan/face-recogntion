from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from face_project.io_utils import load_encodings_file
from face_project.recognition import annotate_face, detect_faces_in_frame, select_largest_face


def resolve_repo_path(path_value: str) -> Path:
    path = Path(path_value)
    return path if path.is_absolute() else REPO_ROOT / path


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Evaluate the recognition pipeline against a local video file.")
    parser.add_argument("--video", required=True, help="Input video path.")
    parser.add_argument("--target-name", required=True, help="Expected identity label for accuracy counting.")
    parser.add_argument("--encodings", default="data/known_encodings.json", help="Path to known_encodings.json.")
    parser.add_argument("--names", default="data/known_names.json", help="Path to known_names.json.")
    parser.add_argument("--resize", type=float, default=0.5, help="Resize ratio for faster inference.")
    parser.add_argument("--tolerance", type=float, default=0.4, help="Face matching tolerance.")
    parser.add_argument("--detection-model", choices=("hog", "cnn"), default="hog", help="Face detector backend.")
    parser.add_argument("--encoding-model", choices=("small", "large"), default="small", help="Face landmark model.")
    parser.add_argument("--output-video", help="Optional path for an annotated output video.")
    return parser


def main() -> int:
    parser = build_arg_parser()
    args = parser.parse_args()

    import cv2

    known_face_encodings, known_face_names = load_encodings_file(
        resolve_repo_path(args.encodings),
        resolve_repo_path(args.names),
    )

    video_path = Path(args.video)
    if not video_path.exists():
        raise SystemExit(f"Video file does not exist: {video_path}")

    input_movie = cv2.VideoCapture(str(video_path))
    if not input_movie.isOpened():
        raise SystemExit(f"Unable to open video: {video_path}")

    output_movie = None
    if args.output_video:
        width = int(input_movie.get(cv2.CAP_PROP_FRAME_WIDTH)) or 640
        height = int(input_movie.get(cv2.CAP_PROP_FRAME_HEIGHT)) or 360
        fps = input_movie.get(cv2.CAP_PROP_FPS) or 30.0
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        output_movie = cv2.VideoWriter(args.output_video, fourcc, fps, (width, height))

    total_frames = 0
    matched_frames = 0
    start_time = time.time()

    try:
        while True:
            ok, frame = input_movie.read()
            if not ok:
                break

            detections = detect_faces_in_frame(
                frame=frame,
                known_face_encodings=known_face_encodings,
                known_face_names=known_face_names,
                resize=args.resize,
                tolerance=args.tolerance,
                detection_model=args.detection_model,
                encoding_model=args.encoding_model,
            )
            largest_face = select_largest_face(detections)

            if largest_face is not None:
                annotate_face(frame, largest_face)
                print(largest_face.name)
                if largest_face.name == args.target_name:
                    matched_frames += 1

            total_frames += 1
            if output_movie is not None:
                output_movie.write(frame)
    finally:
        input_movie.release()
        if output_movie is not None:
            output_movie.release()
        cv2.destroyAllWindows()

    elapsed = max(time.time() - start_time, 1e-9)
    accuracy = matched_frames / total_frames if total_frames else 0.0

    print(f"Frames: {total_frames}")
    print(f"Matched frames: {matched_frames}")
    print(f"Accuracy: {accuracy:.4f}")
    print(f"Elapsed seconds: {elapsed:.4f}")
    print(f"FPS: {total_frames / elapsed:.4f}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
