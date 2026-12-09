from abc import ABC, abstractmethod
from dataclasses import dataclass


def format_duration(seconds: int) -> str:
    """Convert seconds into a readable duration."""
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    remaining = seconds % 60

    if hours > 0:
        return f"{hours}:{minutes:02d}:{remaining:02d}"

    return f"{minutes}:{remaining:02d}"


class Track(ABC):
    """Abstract base class for all tracks."""

    @abstractmethod
    def duration(self) -> int:
        """Return the track duration in seconds."""

    @abstractmethod
    def label(self) -> str:
        """Return the track label."""


@dataclass(frozen=True, order=True)
class Song(Track):
    """Represent an immutable and sortable song."""

    artist: str
    title: str
    seconds: int

    def __post_init__(self) -> None:
        """Validate the song duration."""
        if self.seconds <= 0:
            raise ValueError("Song duration must be greater than zero.")

    def duration(self) -> int:
        """Return the song duration."""
        return self.seconds

    def label(self) -> str:
        """Return the song title and artist."""
        return f"{self.title} - {self.artist}"

    def __str__(self) -> str:
        """Return a readable song description."""
        return f"{self.label()} " f"({format_duration(self.seconds)})"


@dataclass(frozen=True)
class Podcast(Track):
    """Represent an immutable podcast episode."""

    show: str
    episode: int
    title: str
    seconds: int

    def __post_init__(self) -> None:
        """Validate the podcast duration."""
        if self.seconds <= 0:
            raise ValueError("Podcast duration must be greater than zero.")

    def duration(self) -> int:
        """Return the podcast duration."""
        return self.seconds

    def label(self) -> str:
        """Return the podcast episode label."""
        return f"{self.show} #{self.episode}: {self.title}"

    def __str__(self) -> str:
        """Return a readable podcast description."""
        return f"{self.label()} " f"({format_duration(self.seconds)})"
