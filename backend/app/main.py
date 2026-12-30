from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

import pygame
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .audio_player.chord_player import ChordPlayer
from .chord_mapper import get_chord
from .detection.hand_detector import HandDetector

PROJECT_ROOT = Path(__file__).resolve().parents[2]
FRONTEND_DIR = PROJECT_ROOT / "frontend"
AUDIO_DIR = PROJECT_ROOT / "audio"


class GestureStabilizer:
    def __init__(self, required_frames: int = 4) -> None:
        self.required_frames = required_frames
        self.candidate: int | None = None
        self.consecutive_frames = 0
        self.active_gesture: int | None = None

    def update(self, finger_count: int | None) -> bool:
        if finger_count is None or get_chord(finger_count) is None:
            self.candidate = None
            self.consecutive_frames = 0
            self.active_gesture = None
            return False

        if finger_count == self.candidate:
            self.consecutive_frames += 1
        else:
            self.candidate = finger_count
            self.consecutive_frames = 1

        if (
            self.consecutive_frames >= self.required_frames
            and self.active_gesture != finger_count
        ):
            self.active_gesture = finger_count
            return True
        return False


detector: HandDetector | None = None
player: ChordPlayer | None = None
stabilizer = GestureStabilizer()


@asynccontextmanager
async def lifespan(_: FastAPI):
    global detector, player
    detector = HandDetector()
    player = ChordPlayer(AUDIO_DIR)
    yield
    detector.close()


app = FastAPI(title="AI Guitar Chord Player", lifespan=lifespan)


@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/frame")
async def analyze_frame(request: Request) -> dict[str, Any]:
    if detector is None or player is None:
        raise HTTPException(status_code=503, detail="Detection service is not ready.")

    frame_bytes = await request.body()
    if not frame_bytes:
        raise HTTPException(status_code=400, detail="A JPEG frame is required.")

    try:
        finger_count = detector.detect(frame_bytes)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    chord = get_chord(finger_count) if finger_count is not None else None
    should_play = stabilizer.update(finger_count)
    playback_status = "waiting"
    message = "Show 1, 3, or 5 fingers to play a chord."

    if finger_count is None:
        message = "No hand detected."
    elif chord is None:
        message = f"{finger_count} fingers detected. Try 1, 3, or 5."
    elif should_play:
        try:
            player.play(chord)
            playback_status = "playing"
            message = f"Playing {chord} Major."
        except FileNotFoundError as error:
            playback_status = "missing_audio"
            message = str(error)
        except pygame.error as error:
            playback_status = "audio_error"
            message = f"Audio playback failed: {error}"
    else:
        playback_status = "ready"
        message = f"{chord} Major detected. Hold steady to play."

    return {
        "finger_count": finger_count,
        "chord": chord,
        "playback_status": playback_status,
        "message": message,
    }


@app.get("/")
async def frontend() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "index.html")


app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")
