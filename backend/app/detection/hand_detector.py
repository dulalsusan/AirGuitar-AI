from typing import Any

import cv2
import mediapipe as mp
import numpy as np

from .finger_counter import count_raised_fingers


class HandDetector:
    def __init__(self) -> None:
        self._hands = mp.solutions.hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.65,
            min_tracking_confidence=0.6,
        )

    def detect(self, frame_bytes: bytes) -> int | None:
        encoded = np.frombuffer(frame_bytes, dtype=np.uint8)
        frame = cv2.imdecode(encoded, cv2.IMREAD_COLOR)
        if frame is None:
            raise ValueError("The submitted frame is not a valid image.")

        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = self._hands.process(rgb_frame)
        if not result.multi_hand_landmarks or not result.multi_handedness:
            return None

        handedness: Any = result.multi_handedness[0].classification[0].label
        return count_raised_fingers(result.multi_hand_landmarks[0], handedness)

    def close(self) -> None:
        self._hands.close()
