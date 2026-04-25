from __future__ import annotations

import argparse
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from face_project.io_utils import draw_waiting_image, load_encodings_file
from face_project.recognition import RecognitionState, annotate_face, detect_faces_in_frame, now_timestamp, select_largest_face


def resolve_repo_path(path_value: str) -> Path:
    path = Path(path_value)
    return path if path.is_absolute() else REPO_ROOT / path


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run realtime face recognition from the default webcam.")
    parser.add_argument("--encodings", default="data/known_encodings.json", help="Path to known_encodings.json.")
    parser.add_argument("--names", default="data/known_names.json", help="Path to known_names.json.")
    parser.add_argument("--camera-index", type=int, default=0, help="OpenCV camera index.")
    parser.add_argument("--resize", type=float, default=0.25, help="Resize ratio for faster inference.")
    parser.add_argument("--tolerance", type=float, default=0.4, help="Face matching tolerance.")
    parser.add_argument("--joints", type=int, default=30, help="Stable detection window before an event is emitted.")
    parser.add_argument("--detection-model", choices=("hog", "cnn"), default="hog", help="Face detector backend.")
    parser.add_argument("--encoding-model", choices=("small", "large"), default="small", help="Face landmark model.")
    parser.add_argument("--collection-name", default="NusriStaffTemperature", help="WeChat cloud collection name.")
    parser.add_argument("--enable-cloud", action="store_true", help="Upload detections to WeChat cloud.")
    parser.add_argument("--enable-temperature", action="store_true", help="Wait for serial temperature input before recording.")
    parser.add_argument("--disable-flip", action="store_true", help="Disable horizontal mirroring of the webcam feed.")
    return parser


def main() -> int:
    parser = build_arg_parser()
    args = parser.parse_args()

    import cv2

    cloud_client = None
    temperature_reader = None

    if args.enable_cloud:
        from face_project.integrations.wechat_cloud import WechatCloudClient

        cloud_client = WechatCloudClient()

    if args.enable_temperature:
        from face_project.integrations.temperature_serial import TemperatureSerialReader

        temperature_reader = TemperatureSerialReader()

    known_face_encodings, known_face_names = load_encodings_file(
        resolve_repo_path(args.encodings),
        resolve_repo_path(args.names),
    )

    video_capture = cv2.VideoCapture(args.camera_index)
    if not video_capture.isOpened():
        raise SystemExit(f"Unable to open camera index {args.camera_index}.")

    state = RecognitionState(joints=args.joints)
    flip_frame = not args.disable_flip
    waiting_for_name: str | None = None

    try:
        while True:
            ok, frame = video_capture.read()
            if not ok:
                print("Failed to read frame from webcam.")
                break

            if flip_frame:
                frame = cv2.flip(frame, 1)

            display_frame = frame

            if waiting_for_name is not None:
                display_frame = draw_waiting_image(frame)
                temperature = temperature_reader.read_temperature(max_attempts=1, delay=0.0)
                if temperature:
                    event = {"name": waiting_for_name, "temperature": temperature, "time": now_timestamp()}
                    print(f"[temperature] {waiting_for_name}: {temperature}")
                    if cloud_client is not None:
                        cloud_client.add_record(args.collection_name, event)
                    waiting_for_name = None
                    state.reset_window()
            else:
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
                detected_name = None

                if largest_face is not None:
                    annotate_face(display_frame, largest_face)
                    detected_name = largest_face.name

                stable_name = state.update(detected_name)
                if stable_name is not None:
                    if args.enable_temperature:
                        waiting_for_name = stable_name
                        print(f"[stable] {stable_name}. Waiting for temperature input.")
                    else:
                        event = {"name": stable_name, "time": now_timestamp()}
                        print(f"[stable] {stable_name}")
                        if cloud_client is not None:
                            cloud_client.add_record(args.collection_name, event)

            cv2.imshow("Video", display_frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        video_capture.release()
        cv2.destroyAllWindows()
        if temperature_reader is not None:
            temperature_reader.close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
