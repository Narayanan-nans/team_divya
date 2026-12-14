# BrailleVision Studio — Local CPU OCR to Braille Reader Simulator

A full-stack application that runs a **100% local CPU OCR model** (`RapidOCR ONNXRuntime`) on uploaded document page images and converts every extracted word into an animated 6-dot tactile Braille display with video-player-style playback controls.

## Architecture

- **Backend (`backend/`)**: Python Flask + `rapidocr-onnxruntime` (CPU ONNX model) + Grade-1 / UEB Braille 6-dot converter (`braille.py`).
- **Frontend (`frontend/`)**: React + TypeScript + Vite split-screen dashboard:
  - **Left Half**: Drag-and-drop / file picker for document page images, interactive bounding-box highlight of the active word on the page, and clickable extracted word transcript.
  - **Right Half**: Animated 6-dot refreshable Braille cell display with video-player-style controls (Play/Pause, Previous, Next, Restart, Timeline Scrubber, Speed `0.5x–2x`, Loop, Dot Numbers `1–6`, and optional Web Speech API audio sync).

## Quick Start

### 1. Start the Flask Backend (CPU OCR)

```powershell
.\backend\.venv\Scripts\python.exe backend\app.py
```

The backend runs on `http://127.0.0.1:5000`.

### 2. Start the React TypeScript Frontend

```powershell
npm --prefix frontend run dev
```

Open `http://127.0.0.1:5173` in your browser.
