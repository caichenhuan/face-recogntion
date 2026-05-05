# Face Recognition Course Project

[English](README.md) | [简体中文](README.zh-CN.md)

This project demonstrates a face recognition pipeline built with `face_recognition`, `dlib`, and OpenCV. It focuses on realtime webcam recognition, local encoding generation, and offline video evaluation, with optional integrations for temperature sensing and WeChat cloud upload.

## Overview

The project is built with `face_recognition`, `dlib`, and OpenCV. It is designed as a course demo project with three main goals:

- Detect and recognize faces from a webcam feed in real time
- Reduce false positives with multi-frame confirmation
- Support both encoding generation and offline evaluation from local files

Optional extensions are also available for:

- Serial-based temperature sensor input
- WeChat cloud database upload

## Repository Layout

```text
face-recogntion/
├── data/
│   ├── .gitkeep
│   └── README.md
├── scripts/
│   ├── build_encodings.py
│   ├── evaluate_video.py
│   └── run_webcam.py
├── src/
│   └── face_project/
│       ├── integrations/
│       │   ├── temperature_serial.py
│       │   └── wechat_cloud.py
│       ├── io_utils.py
│       └── recognition.py
├── .env.example
├── .gitignore
├── LICENSE
├── README.md
└── requirements.txt
```

## Requirements

- Python 3.10 or newer is recommended
- A webcam is required for realtime recognition
- `face_recognition` depends on `dlib`, so a local C++ build toolchain may be needed on macOS or Linux

Create a virtual environment and install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

The repository pins `setuptools<81` because `face_recognition_models` still relies on `pkg_resources`.

## Data Preparation

This repository does not include personal face images, generated encodings, test videos, or model files. You need to prepare them locally.

Expected inputs:

- A directory of face images with one subdirectory per person
- Generated `data/known_encodings.json`
- Generated `data/known_names.json`
- Optional local evaluation videos

Suggested face image structure:

```text
private-faces/
├── cch/
│   ├── 1.jpg
│   └── 2.jpg
├── ppy/
│   └── 1.jpg
└── zlj/
    ├── 1.jpg
    └── 2.jpg
```

## Usage

### 1. Build face encodings

```bash
python scripts/build_encodings.py --faces-dir private-faces --output-dir data
```

By default, subdirectory names are converted to uppercase display names. The script writes:

- `data/known_encodings.json`
- `data/known_names.json`

### 2. Run realtime webcam recognition

```bash
python scripts/run_webcam.py --encodings data/known_encodings.json --names data/known_names.json
```

Useful options:

- `--enable-cloud` to upload recognized events to WeChat cloud
- `--enable-temperature` to wait for temperature sensor input before recording an event
- `--detection-model cnn` to use the CNN face detector
- `--encoding-model large` to use the heavier landmark model
- `--disable-flip` to disable horizontal mirroring

Press `q` to quit.

### 3. Evaluate against a local video

```bash
python scripts/evaluate_video.py --video local-test.mp4 --target-name CCH --encodings data/known_encodings.json --names data/known_names.json
```

Useful options:

- `--output-video output.mp4` to save an annotated result video
- `--resize` to control inference speed and resolution
- `--tolerance` to adjust face matching strictness

## Optional Integrations

If you want to enable WeChat cloud upload or serial temperature input, configure the environment variables from `.env.example`:

```bash
export WECHAT_APP_ID=your_app_id
export WECHAT_APP_SECRET=your_app_secret
export WECHAT_ENV=your_env_id
export SERIAL_PORT=/dev/tty.usbmodem101
export SERIAL_BAUD=9600
```

Notes:

- WeChat settings are only used with `--enable-cloud`
- Serial settings are only used with `--enable-temperature`
- No real secrets are stored in this repository

## Repository Scope

This repository intentionally excludes:

- Raw face photos and generated personal data
- Test videos, output videos, and large model files
- Bundled third-party source trees
- Reports, presentation slides, and archive material
