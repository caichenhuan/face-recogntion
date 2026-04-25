from __future__ import annotations

import argparse
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from face_project.io_utils import iter_people_images, save_encodings_file


def resolve_repo_path(path_value: str) -> Path:
    path = Path(path_value)
    return path if path.is_absolute() else REPO_ROOT / path


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate known face encodings from a local directory of people photos.")
    parser.add_argument("--faces-dir", required=True, help="Directory that contains one subdirectory per person.")
    parser.add_argument("--output-dir", default="data", help="Directory where the JSON files will be written.")
    parser.add_argument(
        "--display-style",
        choices=("original", "upper"),
        default="upper",
        help="How to derive display names from subdirectory names.",
    )
    return parser


def main() -> int:
    parser = build_arg_parser()
    args = parser.parse_args()

    import face_recognition

    faces_dir = Path(args.faces_dir)
    if not faces_dir.exists():
        raise SystemExit(f"Faces directory does not exist: {faces_dir}")

    known_face_encodings = []
    known_names = []
    skipped_images = 0

    for person_name, image_paths in iter_people_images(faces_dir):
        person_encodings = []
        for image_path in image_paths:
            image = face_recognition.load_image_file(str(image_path))
            encodings = face_recognition.face_encodings(image)
            if len(encodings) != 1:
                skipped_images += 1
                print(f"Skipping {image_path}: expected 1 face, found {len(encodings)}")
                continue
            person_encodings.append(encodings[0])

        if not person_encodings:
            print(f"Skipping {person_name}: no valid face encodings were produced.")
            continue

        known_face_encodings.append(person_encodings)
        known_names.append(person_name.upper() if args.display_style == "upper" else person_name)

    if not known_face_encodings:
        raise SystemExit("No valid encodings were generated.")

    encodings_path, names_path = save_encodings_file(
        known_face_encodings,
        known_names,
        resolve_repo_path(args.output_dir),
    )

    print(f"Wrote encodings for {len(known_names)} identities.")
    print(f"Encodings: {encodings_path}")
    print(f"Names: {names_path}")
    if skipped_images:
        print(f"Skipped images: {skipped_images}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

