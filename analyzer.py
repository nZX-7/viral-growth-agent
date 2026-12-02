"""Step 2: find what works, by comparing groups of your own videos."""

from dataclasses import dataclass
from statistics import median

from agent.data import Video

# With fewer videos than this, a result could easily be luck.
MIN_VIDEOS = 3


@dataclass
class Group:
    name: str
    count: int
    median_views: float
    median_engagement: float

    @property
    def reliable(self) -> bool:
        return self.count >= MIN_VIDEOS


def length_bucket(video: Video) -> str:
    if video.length_seconds <= 20:
        return "short (0-20s)"
    if video.length_seconds <= 40:
        return "medium (21-40s)"
    return "long (41s+)"


def compare(videos: list[Video], key) -> list[Group]:
    """Group videos by `key` and rank the groups, best first.

    We use the median (the middle value) so one lucky viral video
    does not distort the picture. Reliable groups are listed first.
    """
    groups: dict[str, list[Video]] = {}
    for video in videos:
        groups.setdefault(key(video), []).append(video)
    result = [
        Group(
            name,
            len(items),
            median(v.views for v in items),
            median(v.engagement_rate for v in items),
        )
        for name, items in groups.items()
    ]
    return sorted(result, key=lambda g: (g.reliable, g.median_views), reverse=True)


def analyze(videos: list[Video]) -> dict:
    return {
        "total": len(videos),
        "median_views": median(v.views for v in videos),
        "median_engagement": median(v.engagement_rate for v in videos),
        "top_videos": sorted(videos, key=lambda v: v.views, reverse=True)[:3],
        "topics": compare(videos, lambda v: v.topic),
        "hooks": compare(videos, lambda v: v.hook_style),
        "lengths": compare(videos, length_bucket),
    }


def best(groups: list[Group]) -> Group | None:
    """The leading group, only if it has enough videos and something to beat."""
    reliable = [g for g in groups if g.reliable]
    if len(reliable) < 2 or reliable[0].median_views == reliable[1].median_views:
        return None
    return reliable[0]
