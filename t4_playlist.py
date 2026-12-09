from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterator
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


class Playlist:
    """Manage an ordered collection of tracks."""

    def __init__(
        self,
        name: str,
        tracks: list[Track] | None = None,
    ) -> None:
        """Initialize a playlist."""
        self.name = name
        self._tracks: list[Track] = []

        if tracks is not None:
            for track in tracks:
                self.add(track)

    def add(self, track: Track) -> None:
        """Add a track and reject duplicates."""
        if track in self._tracks:
            title = track.label()

            if isinstance(track, Song):
                title = track.title

            raise ValueError(f"'{title}' is already in {self.name}.")

        self._tracks.append(track)

    @property
    def total_duration(self) -> int:
        """Return the total duration in seconds."""
        return sum(track.duration() for track in self._tracks)

    def __len__(self) -> int:
        """Return the number of tracks."""
        return len(self._tracks)

    def __getitem__(self, index: int | slice) -> Track | Playlist:
        """Return a track or a sliced playlist."""
        if isinstance(index, slice):
            return Playlist(self.name, self._tracks[index])

        return self._tracks[index]

    def __iter__(self) -> Iterator[Track]:
        """Iterate over playlist tracks."""
        return iter(self._tracks)

    def __contains__(self, item: object) -> bool:
        """Search for a track or its title."""
        if isinstance(item, str):
            for track in self._tracks:
                if isinstance(track, (Song, Podcast)):
                    if track.title == item:
                        return True

                if track.label() == item:
                    return True

            return False

        return item in self._tracks

    def __eq__(self, other: object) -> bool:
        """Compare playlists by tracks and order."""
        if not isinstance(other, Playlist):
            return NotImplemented

        return self._tracks == other._tracks

    def __add__(self, other: "Playlist") -> "Playlist":
        """Merge playlists without duplicate tracks."""
        merged = Playlist(
            f"{self.name} + {other.name}",
            self._tracks,
        )

        for track in other:
            if track not in merged:
                merged.add(track)

        return merged

    def __repr__(self) -> str:
        """Return the playlist representation."""
        return f"Playlist({self.name!r}, " f"{len(self)} tracks)"

    def __str__(self) -> str:
        """Return a readable playlist summary."""
        return (
            f"{self.name}: {len(self)} tracks, "
            f"{format_duration(self.total_duration)}"
        )
