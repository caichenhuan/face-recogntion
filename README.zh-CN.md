# 人脸识别课程项目

[English](README.md) | [简体中文](README.zh-CN.md)

这个项目展示了一个基于 `face_recognition`、`dlib` 和 OpenCV 的人脸识别流程，重点覆盖实时摄像头识别、本地编码生成和离线视频评估，并保留测温与微信云上传作为可选集成能力。

## 项目概览

项目基于 `face_recognition`、`dlib` 和 OpenCV，定位为课程展示项目，主要目标包括：

- 从摄像头画面中实时检测并识别人脸
- 通过多帧确认降低误识别概率
- 支持从本地文件生成编码，并基于本地视频进行离线评估

同时也保留了以下可选扩展：

- 基于串口的温度传感器输入
- 微信云数据库上传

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

## 环境要求

- 建议使用 Python 3.10 或以上版本
- 实时识别需要可用的摄像头
- `face_recognition` 依赖 `dlib`，因此在 macOS 或 Linux 上可能需要本地 C++ 编译工具链

建议先创建虚拟环境并安装依赖：

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

仓库将 `setuptools` 固定为 `<81`，因为 `face_recognition_models` 仍然依赖 `pkg_resources`。

## 数据准备

这个仓库不包含私人脸部照片、生成后的编码文件、测试视频或模型文件，你需要在本地自行准备。

需要准备的输入包括：

- 一个按人物分子目录的人脸图片目录
- 生成后的 `data/known_encodings.json`
- 生成后的 `data/known_names.json`
- 可选的本地评估视频

建议的人脸图片目录结构如下：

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

## 使用方式

### 1. 生成人脸编码

```bash
python scripts/build_encodings.py --faces-dir private-faces --output-dir data
```

默认情况下，子目录名称会被转换为大写显示名。脚本会生成：

- `data/known_encodings.json`
- `data/known_names.json`

### 2. 运行实时摄像头识别

```bash
python scripts/run_webcam.py --encodings data/known_encodings.json --names data/known_names.json
```

常用参数：

- `--enable-cloud`：将识别事件上传到微信云
- `--enable-temperature`：在记录事件前等待温度传感器输入
- `--detection-model cnn`：使用 CNN 人脸检测器
- `--encoding-model large`：使用更重的人脸关键点模型
- `--disable-flip`：关闭水平镜像

按 `q` 退出程序。

### 3. 使用本地视频评估

```bash
python scripts/evaluate_video.py --video local-test.mp4 --target-name CCH --encodings data/known_encodings.json --names data/known_names.json
```

常用参数：

- `--output-video output.mp4`：保存带标注的输出视频
- `--resize`：控制推理分辨率和速度
- `--tolerance`：调整人脸匹配严格程度

## 可选集成

如果你要启用微信云上传或串口温度输入，请根据 `.env.example` 配置环境变量：

```bash
export WECHAT_APP_ID=your_app_id
export WECHAT_APP_SECRET=your_app_secret
export WECHAT_ENV=your_env_id
export SERIAL_PORT=/dev/tty.usbmodem101
export SERIAL_BAUD=9600
```

说明：

- 微信云配置仅在传入 `--enable-cloud` 时使用
- 串口配置仅在传入 `--enable-temperature` 时使用
- 仓库中不包含任何真实密钥

## 仓库范围

仓库当前有意排除了以下内容：

- 原始人脸照片和生成的个人数据
- 测试视频、输出视频和大型模型文件
- 打包的第三方源码目录
- 报告、演示文稿和归档资料
