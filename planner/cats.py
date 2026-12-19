from __future__ import annotations

from pathlib import Path
from typing import Literal

CatRole = Literal[
    "ask",
    "celebration",
    "date",
    "time",
    "activity",
    "food",
    "summary",
    "decline",
]

CAT_IMAGES: dict[CatRole, str] = {
    "ask": "cat-pleading.png",
    "celebration": "cat-celebrating.png",
    "date": "cat-calendar.png",
    "time": "cat-clock.png",
    "activity": "cat-picnic.png",
    "food": "cat-eating.png",
    "summary": "cat-couple.png",
    "decline": "cat-sad.png",
}


def cat_image_path(role: CatRole) -> Path:
    """Return the bundled watercolor illustration for a screen role."""
    return Path(__file__).parent / "assets" / CAT_IMAGES[role]
