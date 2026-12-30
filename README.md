# AI-Based Hand Gesture Guitar Chord Player

Play guitar chords by holding up a hand gesture to your webcam. The browser frontend captures camera frames, and the Python backend uses MediaPipe to count raised fingers:

| Raised fingers | Chord |
|---:|---|
| 1 | C Major |
| 3 | F Major |
| 5 | G Major |
| Any other count / no hand | No chord |

The backend waits for a supported gesture to remain steady before triggering it, and does not replay while that same gesture is held. Remove your hand or change the gesture before triggering again.

## Project structure

```text
ai-guitar-chord-player/
├── audio/                         # Add C.wav, F.wav, and G.wav here
├── backend/
│   ├── app/
│   │   ├── audio_player/
│   │   ├── detection/
│   │   ├── chord_mapper.py
│   │   └── main.py
│   └── requirements.txt
├── frontend/
│   ├── app.js
│   ├── index.html
│   └── styles.css
├── .gitignore
└── README.md
```

## Requirements

- Windows 10/11 or a supported Linux distribution
- Python 3.10–3.12 and pip
- A webcam and an audio output device
- Guitar chord WAV recordings (optional for gesture detection; required for sound)

The application uses OpenCV and MediaPipe for hand landmark detection, FastAPI to serve the frontend and detection API, and Pygame for audio playback. A GPU is not required.

## Run the application

Run all commands from the project root (the directory containing this README).

### Windows PowerShell

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r backend\requirements.txt
python -m uvicorn backend.app.main:app --reload
```

If PowerShell prevents environment activation, either allow it for the current terminal with `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` and activate again, or run the virtual environment's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --reload
```

### Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r backend/requirements.txt
python -m uvicorn backend.app.main:app --reload
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000), select **Start camera**, and allow camera access. The browser camera is only used on the local page; frames are sent to the local backend for detection. Keep the terminal running while using the app. Press `Ctrl+C` in that terminal to stop it.

## Add chord audio

Put three WAV recordings in the `audio/` folder:

```text
audio/
├── C.wav
├── F.wav
└── G.wav
```

Use audio that you own or have permission to use. The project does not include copyrighted recordings. Without these files, gesture detection still works and the app reports which audio file is missing when a chord is triggered.

## Troubleshooting

- **Camera does not start:** use `http://127.0.0.1:8000`, allow camera permission in the browser, and close other apps using the webcam.
- **Camera cannot be found:** check that the webcam is connected and enabled by the operating system.
- **No hand is detected:** improve lighting, keep the full hand in view, and face your palm toward the camera.
- **No sound:** check system audio output and verify the corresponding `audio/<chord>.wav` file exists and is a playable WAV.
- **Dependency installation fails:** use Python 3.10–3.12 and install into a fresh virtual environment.

## License

Add a license before distributing the project. Without a selected license, the source code is all rights reserved by default.
