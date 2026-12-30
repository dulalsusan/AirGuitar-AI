from pathlib import Path

import pygame


class ChordPlayer:
    def __init__(self, audio_dir: Path) -> None:
        self._audio_dir = audio_dir
        self._initialized = False

    def play(self, chord: str) -> None:
        audio_path = self._audio_dir / f"{chord}.wav"
        if not audio_path.is_file():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")

        if not self._initialized:
            pygame.mixer.init()
            self._initialized = True
        pygame.mixer.music.load(str(audio_path))
        pygame.mixer.music.play()
