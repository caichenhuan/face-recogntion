# Face Recognition Course Project

中文简介：这是一个从 FYP 原始资料中整理出来的课程项目仓库，聚焦于本地摄像头人脸识别主流程，并把测温串口、微信云数据库同步保留为可选扩展。仓库只保留可公开展示和可复现的代码、配置模板与说明文档，不包含论文、PPT、第三方源码镜像、原始人脸样本、模型文件和测试视频。

English summary: This repository is a cleaned public version of an FYP face recognition project. It keeps the local webcam recognition pipeline as the main workflow and turns the temperature sensor plus WeChat cloud sync into optional integrations. Private datasets, reports, videos, and bundled third-party source trees are intentionally excluded.

## 项目背景

本项目基于 `face_recognition`、`dlib` 和 OpenCV，实现一个用于课程展示的人脸识别原型系统。核心目标包括：

- 从摄像头实时检测并识别人脸
- 使用多帧联合判断减少偶发误识别
- 支持从本地照片目录生成已知人脸编码
- 支持用本地视频评估识别准确率与处理速度
- 在需要时接入串口测温模块和微信云开发数据库

## 仓库结构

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

## 环境准备

建议使用 Python 3.10 或以上版本。

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

`face_recognition` 依赖 `dlib`。在 macOS / Linux 上，如果安装失败，通常需要先准备编译环境，例如 `cmake`、C++ 编译器和系统头文件。若你只需要阅读代码或查看命令帮助，项目脚本在 `--help` 场景下不会要求这些依赖已安装。

当前 `requirements.txt` 额外固定了 `setuptools<81`，这是为了兼容 `face_recognition_models` 仍在使用的 `pkg_resources` 接口。

## 数据准备

仓库默认不提交任何私人数据或生成结果。你需要自行准备：

- 人脸照片目录：每个人一个子目录，目录名作为默认显示名来源
- 编码文件：`data/known_encodings.json` 与 `data/known_names.json`
- 可选评估视频：本地单独保存，不要提交到仓库

建议的人脸照片目录结构：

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

## 运行方式

### 1. 生成编码文件

```bash
python scripts/build_encodings.py --faces-dir private-faces --output-dir data
```

默认会把子目录名转换为大写显示名，并生成：

- `data/known_encodings.json`
- `data/known_names.json`

### 2. 实时摄像头识别

```bash
python scripts/run_webcam.py --encodings data/known_encodings.json --names data/known_names.json
```

可选参数：

- `--enable-cloud`：开启微信云数据库写入
- `--enable-temperature`：开启串口测温流程
- `--detection-model cnn`：切换为 CNN 检测器，通常更准但更慢
- `--encoding-model large`：切换到更重的人脸关键点模型；默认使用兼容性更好的 `small`
- `--disable-flip`：关闭摄像头画面镜像

按 `q` 退出。

### 3. 本地视频评估

```bash
python scripts/evaluate_video.py --video local-test.mp4 --target-name CCH --encodings data/known_encodings.json --names data/known_names.json
```

可选参数：

- `--output-video output.mp4`：输出带标注的视频
- `--resize`：控制评估分辨率缩放比例
- `--tolerance`：控制匹配阈值

## 可选扩展配置

如果需要启用微信云数据库或串口测温，请复制 `.env.example` 并在本地配置环境变量。

```bash
export WECHAT_APP_ID=your_app_id
export WECHAT_APP_SECRET=your_app_secret
export WECHAT_ENV=your_env_id
export SERIAL_PORT=/dev/tty.usbmodem101
export SERIAL_BAUD=9600
```

说明：

- 只有在传入 `--enable-cloud` 时才会读取微信云配置
- 只有在传入 `--enable-temperature` 时才会读取串口配置
- 仓库不包含任何真实密钥；如果旧项目中的密钥仍然有效，应立即在平台侧轮换

## 隐私与公开仓库说明

本仓库已经有意排除以下内容：

- 原始人脸照片与编码结果
- 测试视频、输出视频、模型文件
- 第三方源码镜像目录
- 课程论文、答辩 PPT 与其他归档资料

如果你打算继续公开维护该仓库，建议始终把私人数据放在仓库外部，并只把可复现代码和文档提交到 GitHub。
