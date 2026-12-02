"""Step 1: read the video results from a CSV (spreadsheet) file."""

import csv
from dataclasses import dataclass

COUNT_COLUMNS = ["views", "likes", "comments", "shares", "saves", "length_seconds"]
TEXT_COLUMNS = ["title", "topic", "hook_style"]


class DataError(Exception):
    """A problem in the input file, described in plain language."""


@dataclass
class Video:
    title: str
    topic: str
    hook_style: str
    length_seconds: int
    views: int
    likes: int
    comments: int
    shares: int
    saves: int

    @property
    def engagement_rate(self) -> float:
        """Share of views that led to a like, comment, share or save."""
        if self.views == 0:
            return 0.0
        return (self.likes + self.comments + self.shares + self.saves) / self.views


def load_videos(path: str) -> list[Video]:
    try:
        # "utf-8-sig" also accepts files saved by Excel.
        with open(path, newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            headers = reader.fieldnames or []
            missing = [c for c in TEXT_COLUMNS + COUNT_COLUMNS if c not in headers]
            if missing:
                raise DataError(f"The file is missing these columns: {', '.join(missing)}")
            videos = [_to_video(row, reader.line_num) for row in reader]
    except FileNotFoundError:
        raise DataError(f"I could not find the file: {path}") from None
    except UnicodeDecodeError:
        raise DataError("Please save the file as 'CSV UTF-8' and try again.") from None
    if not videos:
        raise DataError("The file has column names but no videos.")
    return videos


def _to_video(row: dict, line: int) -> Video:
    values = {}
    for column in TEXT_COLUMNS:
        text = (row.get(column) or "").strip()
        if not text:
            raise DataError(f"Line {line}: '{column}' is empty.")
        # Lower-case labels so "Tutorial" and "tutorial" are one group.
        values[column] = text if column == "title" else text.lower()
    for column in COUNT_COLUMNS:
        text = (row.get(column) or "").strip()
        if not (text.isascii() and text.isdigit()):
            raise DataError(
                f"Line {line}: '{column}' must be a whole number such as 1500, got '{text}'."
            )
        values[column] = int(text)
    return Video(**values)
