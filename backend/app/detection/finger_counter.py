from typing import Any


def count_raised_fingers(hand_landmarks: Any, handedness: str) -> int:
    """Count extended fingers from MediaPipe's normalized hand landmarks."""
    landmarks = hand_landmarks.landmark
    raised = 0

    # For non-thumb fingers, an extended fingertip is above its middle joint.
    for tip_index, joint_index in ((8, 6), (12, 10), (16, 14), (20, 18)):
        if landmarks[tip_index].y < landmarks[joint_index].y:
            raised += 1

    thumb_tip = landmarks[4]
    thumb_joint = landmarks[3]
    if handedness == "Right":
        thumb_extended = thumb_tip.x < thumb_joint.x
    else:
        thumb_extended = thumb_tip.x > thumb_joint.x
    if thumb_extended:
        raised += 1

    return raised
