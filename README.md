# GestureOS

**Control Your World. Without Touch.**

GestureOS is a touchless Windows 10/11 desktop control system powered by Python, OpenCV, MediaPipe, and PySide6. It translates real-time webcam hand gestures into mouse, keyboard, media, volume, brightness, and presentation controls.

## Features

- **Touchless Mouse Control**: Smooth cursor movement, left-click, double-click, right-click, drag-and-drop, and vertical/horizontal scrolling.
- **Smart Control Modes**: Mouse Mode, Presentation Mode, Media Mode, Scroll Mode, and Custom Mode.
- **Windows System Controls**: Volume (Pycaw), Brightness (WMI/DDC-CI with graceful fallback), Media playback, Window switching.
- **Futuristic Desktop UI**: Cyber-dark glassmorphism interface with 7 dedicated pages (Dashboard, Live Control Studio, Gesture Library, Settings, Calibration Center, Activity History, About & Help).
- **Local Privacy**: 100% local webcam processing. No video recording or cloud upload.

## Installation

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Running the Application

```powershell
.venv\Scripts\python.exe main.py
```

## Running Tests

```powershell
.venv\Scripts\pytest.exe -v
```

## Building Windows Executable

```powershell
.venv\Scripts\pyinstaller.exe --noconfirm --clean --windowed --name GestureOS --add-data "config;config" main.py
```

The standalone executable will be generated in `dist/GestureOS/GestureOS.exe`.
