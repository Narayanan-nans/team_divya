# team_divya — BrailleVision Studio

A full-stack **Local CPU OCR to Braille Reader Simulation** application built with **Python Flask** (backend) and **React + TypeScript** (frontend).

Upload any document page image (`PNG`, `JPG`, `WEBP`, `BMP`, `TIFF`) and the app runs a **100% local CPU OCR model** (`RapidOCR ONNXRuntime` with PP-OCRv4 models) to extract every word, highlight it on the document, and animate it word-by-word on a **6-dot tactile Braille display** with video-player-style controls.

---

## Features

- **100% Local CPU OCR**: Powered by `rapidocr-onnxruntime` (PaddleOCR PP-OCRv4 ONNX models) — no GPU or cloud API key required.
- **50/50 Split-Screen Dashboard**:
  - **Left Half (Document Page)**: Drag-and-drop / file picker image upload, sample document loader, live bounding-box highlight of the active word, and clickable extracted word transcript.
  - **Right Half (Braille Reader Simulation)**: Animated 6-dot Grade-1 / UEB Braille cells, Unicode Braille display, dot numbers (`1–6`) toggle, previous/current/next word context ribbon, optional spoken audio sync, and video-player controls (**Play/Pause**, **Previous**, **Next**, **Restart**, **Timeline Scrubber**, **Loop**, and **0.5x–2x** speed).

---

## Step 1: Install Prerequisites (Start From Scratch)

If you are setting up on a fresh Windows computer, install these tools first:

### 1.1 Install Visual Studio Code (VS Code)
1. Download VS Code from https://code.visualstudio.com/
2. Run the installer and follow the prompts (check **"Add to PATH"** and **"Open with Code"** if offered).

### 1.2 Install Git
1. Download Git for Windows from https://git-scm.com/downloads
2. Run the installer with the default options.

### 1.3 Install Python (3.10 or newer)
1. Download Python from https://www.python.org/downloads/
2. Run the installer.
3. **Important:** Check the box **"Add python.exe to PATH"** at the bottom of the first installer screen, then click **Install Now**.

### 1.4 Install Node.js (LTS) & npm
1. Download the **LTS** version of Node.js from https://nodejs.org/
2. Run the installer with the default options (this installs both `node` and `npm`).

### 1.5 Verify Installations
Close and reopen your terminal (or open a new terminal inside VS Code with `` Ctrl + ` ``) and run:

```powershell
git --version
python --version
node --version
npm --version
```

All four commands should print version numbers without errors.

---

## Step 2: Clone the Project & Open in VS Code

```powershell
git clone https://github.com/Narayanan-nans/team_divya.git
cd team_divya
code .
```

Open the integrated terminal in VS Code using `` Ctrl + ` `` (or **Terminal → New Terminal**).

---

## Step 3: Set Up the Python Flask Backend (`.venv`)

From the project root (`team_divya`):

### 3.1 Create the Virtual Environment
```powershell
python -m venv backend\.venv
```

### 3.2 Activate the Virtual Environment (Optional)
In PowerShell:
```powershell
.\backend\.venv\Scripts\Activate.ps1
```

> **Note (PowerShell Execution Policy):** If Windows blocks `Activate.ps1`, either run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, or skip activation and call `.\backend\.venv\Scripts\pip.exe` and `.\backend\.venv\Scripts\python.exe` directly as shown below.

### 3.3 Install Python Dependencies
```powershell
.\backend\.venv\Scripts\pip.exe install -r backend\requirements.txt
```

This installs `flask`, `flask-cors`, `rapidocr-onnxruntime`, `Pillow`, `numpy`, and `onnxruntime`.

### 3.4 (Optional) Test the Local CPU OCR Pipeline
```powershell
.\backend\.venv\Scripts\python.exe backend\test_ocr.py
```

You should see the detected word count, Braille output, and `ALL OCR + BRAILLE CHECKS PASSED!`.

---

## Step 4: Set Up the React + TypeScript Frontend

From the project root (`team_divya`), install the npm packages:

```powershell
cd frontend
npm install
cd ..
```

*(Or directly from the project root: `npm --prefix frontend install`)*

---

## Step 5: Run the Application

You need **two terminals** running at the same time (click the **`+`** icon in the VS Code terminal panel to open a second terminal).

### Terminal 1 — Start the Flask CPU OCR Backend
```powershell
.\backend\.venv\Scripts\python.exe backend\app.py
```
Wait until you see:
```text
OCR model ready on CPU. Starting Flask server on http://127.0.0.1:5000
```

### Terminal 2 — Start the React TypeScript Frontend
```powershell
cd frontend
npm run dev
```
Wait until you see:
```text
➜  Local:   http://127.0.0.1:5173/
```

### Open in Browser
Open **http://127.0.0.1:5173/** in Chrome, Edge, or any modern browser.

---

## Step 6: Using the Dashboard

1. Confirm the top-right status badge shows **`RapidOCR ONNXRuntime (CPU)`**.
2. Click **Load Sample Page** to test immediately, or drag and drop / select any document image on the left pane.
3. Watch each extracted word animate in 6-dot Braille on the right pane while the active word is highlighted on the document page.
4. Use the video-style player controls or keyboard shortcuts:
   - `Space` — Play / Pause
   - `←` / `→` — Previous / Next Word
   - `R` — Restart from the first word
   - Click any word in **Extracted Words** (or click a bounding box) to jump directly to it.
   - Toggle **Dots 1–6** to display Braille dot numbers and **Audio** to hear each word read aloud.

---

## Stopping the Servers

Press `Ctrl + C` in both Terminal 1 (Flask) and Terminal 2 (Vite) to stop the application.

---

## Project Structure

```text
team_divya/
├── backend/
│   ├── app.py                  # Flask REST API (/api/health, /api/ocr, /api/braille, /api/sample-image)
│   ├── ocr_engine.py           # Local CPU RapidOCR (PP-OCRv4 ONNX) + reading-order sorting
│   ├── braille.py              # Grade-1 / UEB 6-dot Braille converter
│   ├── create_sample_image.py  # Generates sample_document.png for testing
│   ├── test_ocr.py             # End-to-end local CPU OCR & Braille test script
│   └── requirements.txt        # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── App.tsx             # Split-screen dashboard & playback controller
│   │   ├── components/
│   │   │   ├── DocumentPane.tsx      # Upload dropzone, image viewer, bbox overlay & word list
│   │   │   ├── BraillePlayerPane.tsx # Animated Braille stage & video-style controls
│   │   │   └── BrailleCellView.tsx   # Individual 6-dot tactile Braille cell component
│   │   ├── styles.css          # Dashboard layout & tactile pin animations
│   │   └── types.ts            # TypeScript API/data interfaces
│   ├── package.json
│   └── vite.config.ts          # Dev server proxy (/api -> http://127.0.0.1:5000)
├── .gitignore
└── README.md
```
