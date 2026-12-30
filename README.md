# CV Smart Doc Scanner

![OpenCV](https://img.shields.io/badge/OpenCV-4.8%2B-5C3EE8?logo=opencv&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)
[![Live Demo](https://img.shields.io/badge/Live_Demo-GitHub_Pages-00C853?logo=github)](https://tanayprobo.github.io/cv-smart-doc-scanner/)

> **Automatic 4-point contour document detector with perspective warp and adaptive B&W enhancement.**

Category: **Document, Analysis & Utilities**

## Features

- Detects largest quadrilateral page contour with Canny + approxPolyDP
- Orders corners and computes homography warp to flat top-down view
- Shows side-by-side original detection and crisp scanned preview


## Live Web Deployment

Run directly in your browser (webcam, image upload, or built-in animated demo — zero install):

👉 **https://tanayprobo.github.io/cv-smart-doc-scanner/**

## Installation

```bash
git clone https://github.com/tanayProbo/cv-smart-doc-scanner.git
cd cv-smart-doc-scanner
pip install -r requirements.txt
```

## Usage

Run with live webcam:

```bash
python main.py
```

Run with an image or video file:

```bash
python main.py --input path/to/video_or_image
```

Run in built-in synthetic demo mode (no webcam required):

```bash
python main.py --demo --save-frame output.png --max-frames 30
```

## Controls

- `b`: Toggle adaptive B&W / color scan
- `q` or `Esc`: Quit
- `s`: Save a snapshot PNG

## Tech Stack

- Python 3
- OpenCV (`cv2`)
- NumPy

## License

MIT © 2026 [tanayProbo](https://github.com/tanayProbo)
