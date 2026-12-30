CHORD_MAPPING = {
    1: "C",
    3: "F",
    5: "G",
}


def get_chord(finger_count: int) -> str | None:
    return CHORD_MAPPING.get(finger_count)
