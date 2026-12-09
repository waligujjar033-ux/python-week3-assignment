from __future__ import annotations

import argparse
from abc import ABC, abstractmethod
from collections.abc import Iterator
from dataclasses import FrozenInstanceError, dataclass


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


def demo() -> None:
    """Demonstrate playlist features."""

    song1 = Song("Noor Band", "City Lights", 214)
    song2 = Song("The Hollow Bells", "Monsoon Road", 247)
    song3 = Song("Aria Khan", "Paper Boats", 189)
    song4 = Song("Noor Band", "Late Train", 265)
    song5 = Song("Saif & Mehr", "Chai at Midnight", 232)

    podcast = Podcast("Code Chai", 42, "Decorators explained", 1830)

    road_trip = Playlist("Road Trip", [song1, song2, song3])

    late_night = Playlist("Late Night", [song4, song2, song5])

    print(road_trip)

    for number, track in enumerate(road_trip, start=1):
        print(f" {number}. {track}")

    print(late_night)
    print()

    merged = road_trip + late_night

    print(merged)

    merged.add(podcast)

    print(
        f"After adding a podcast: {len(merged)} tracks, "
        f"{format_duration(merged.total_duration)}"
    )

    print(f"First: {merged[0]}")
    print(f"Last: {merged[-1]}")
    print(f"Slice [1:3]: {merged[1:3]!r}")
    print(f"'Late Train' in merged: {'Late Train' in merged}")

    road_trip_copy = Playlist("Road Trip copy", [song1, song2, song3])

    print(f"Road Trip == Road Trip copy: " f"{road_trip == road_trip_copy}")

    print()
    print("Songs sorted (artist, then title):")

    songs = [song1, song2, song3, song4, song5]

    for song in sorted(songs):
        print(f" {song}")

    print()

    try:
        Track()  # type: ignore[abstract]
    except TypeError:
        print("Error: Track is abstract and cannot be created.")

    try:
        song1.seconds = 300  # type: ignore[misc]
    except FrozenInstanceError as error:
        print(f"Error: {error}")

    try:
        road_trip.add(song2)
    except ValueError as error:
        print(f"Error: {error}")


def run_tests() -> None:
    """Test playlist functionality using assertions."""

    song1 = Song("Noor Band", "City Lights", 214)
    song2 = Song("The Hollow Bells", "Monsoon Road", 247)
    song3 = Song("Aria Khan", "Paper Boats", 189)

    podcast = Podcast("Code Chai", 42, "Decorators explained", 1830)

    p1 = Playlist("Road Trip", [song1, song2])
    p2 = Playlist("Late Night", [song2, song3])

    # Test 1: Playlist length
    assert len(p1) == 2

    # Test 2: Positive indexing
    assert p1[0] == song1

    # Test 3: Negative indexing
    assert p1[-1] == song2

    # Test 4: Total duration
    assert p1.total_duration == 461

    # Test 5: Track membership
    assert song1 in p1

    # Test 6: Title membership
    assert "City Lights" in p1

    # Test 7: Missing track
    assert song3 not in p1

    # Test 8: Iteration
    assert list(p1) == [song1, song2]

    # Test 9: Playlist equality
    assert p1 == Playlist("Copy", [song1, song2])

    # Test 10: Playlist order
    assert p1 != Playlist("Reverse", [song2, song1])

    # Test 11: Merge without duplicates
    merged = p1 + p2
    assert len(merged) == 3

    # Test 12: Merged playlist name
    assert merged.name == "Road Trip + Late Night"

    # Test 13: Playlist slicing
    assert merged[0:2] == p1

    # Test 14: Song sorting
    assert sorted([song1, song2, song3]) == [song3, song1, song2]

    # Test 15: Podcast addition
    merged.add(podcast)
    assert len(merged) == 4

    # Test 16: Duration formatting
    assert format_duration(214) == "3:34"

    # Test 17: Hour formatting
    assert format_duration(3661) == "1:01:01"

    # Test 18: Podcast label
    assert podcast.label() == ("Code Chai #42: Decorators explained")

    # Test 19: Duplicate rejection
    try:
        p1.add(song1)
    except ValueError:
        pass
    else:
        assert False, "Duplicate track was accepted."

    # Test 20: Invalid duration
    try:
        Song("Artist", "Invalid Song", 0)
    except ValueError:
        pass
    else:
        assert False, "Invalid duration was accepted."

    print("All tests passed.")


def main() -> None:
    """Run the playlist demonstration or tests."""

    parser = argparse.ArgumentParser(description="Playlist System")

    parser.add_argument(
        "--test",
        action="store_true",
        help="Run assertion tests",
    )

    args = parser.parse_args()

    if args.test:
        run_tests()
    else:
        demo()


if __name__ == "__main__":
    main()
