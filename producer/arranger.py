"""Song arrangement and structure."""
from dataclasses import dataclass, field
from typing import List, Optional, Set
from producer.midi_writer import TrackData, NoteEvent


@dataclass
class Section:
    """A song section (intro, verse, chorus, etc.)."""
    name: str
    bars: int
    tracks: List[str] = field(default_factory=list)  # Track names to include


class Arranger:
    """Creates and applies song structure."""

    def __init__(self, total_bars: int, seed: Optional[int] = None):
        self.total_bars = total_bars

    def create_structure(self) -> List[Section]:
        """Create a song structure that fits the total bars."""
        sections = []
        remaining = self.total_bars

        # Simple structure: intro -> main -> outro
        if remaining >= 16:
            intro_bars = min(4, remaining // 4)
            sections.append(Section(
                name="intro",
                bars=intro_bars,
                tracks=["Drums", "Chords"]  # Sparse intro
            ))
            remaining -= intro_bars

        if remaining >= 8:
            outro_bars = min(4, remaining // 4)
            main_bars = remaining - outro_bars

            sections.append(Section(
                name="main",
                bars=main_bars,
                tracks=["Drums", "Bass", "Chords", "Melody"]  # Full
            ))

            sections.append(Section(
                name="outro",
                bars=outro_bars,
                tracks=["Drums", "Chords"]  # Sparse outro
            ))
        else:
            # Short song, just use everything
            sections.append(Section(
                name="main",
                bars=remaining,
                tracks=["Drums", "Bass", "Chords", "Melody"]
            ))

        return sections

    def apply_arrangement(self, tracks: List[TrackData]) -> List[TrackData]:
        """Apply arrangement structure to tracks.

        Filters notes from tracks based on which sections include them.
        """
        sections = self.create_structure()

        # Build time ranges for each track
        track_ranges: dict[str, List[tuple[float, float]]] = {t.name: [] for t in tracks}

        current_bar = 0
        beats_per_bar = 4

        for section in sections:
            section_start = current_bar * beats_per_bar
            section_end = (current_bar + section.bars) * beats_per_bar

            for track_name in section.tracks:
                if track_name in track_ranges:
                    track_ranges[track_name].append((section_start, section_end))

            current_bar += section.bars

        # Filter notes for each track
        arranged_tracks = []
        for track in tracks:
            ranges = track_ranges.get(track.name, [])
            if not ranges:
                # Track not in any section, include empty
                arranged_tracks.append(TrackData(
                    name=track.name,
                    channel=track.channel,
                    notes=[]
                ))
                continue

            filtered_notes = []
            for note in track.notes:
                for start, end in ranges:
                    if start <= note.start < end:
                        filtered_notes.append(note)
                        break

            arranged_tracks.append(TrackData(
                name=track.name,
                channel=track.channel,
                notes=filtered_notes
            ))

        return arranged_tracks
