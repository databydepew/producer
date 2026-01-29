"""MIDI file writer using midiutil."""
from dataclasses import dataclass, field
from typing import List
from midiutil import MIDIFile


@dataclass
class NoteEvent:
    """A single note event."""
    pitch: int       # MIDI pitch (0-127)
    start: float     # Start time in beats
    duration: float  # Duration in beats
    velocity: int = 100  # Note velocity (0-127)


@dataclass
class TrackData:
    """Data for a single MIDI track."""
    name: str
    channel: int
    notes: List[NoteEvent] = field(default_factory=list)


class MidiWriter:
    """Writes multi-track MIDI files."""

    def __init__(self, tempo: int = 120):
        self.tempo = tempo
        self.tracks: List[TrackData] = []

    def add_track(self, track: TrackData) -> None:
        """Add a track to the MIDI file."""
        self.tracks.append(track)

    def write(self, filename: str) -> None:
        """Write all tracks to a MIDI file."""
        num_tracks = max(len(self.tracks), 1)
        midi = MIDIFile(num_tracks)

        for i, track in enumerate(self.tracks):
            midi.addTrackName(i, 0, track.name)
            midi.addTempo(i, 0, self.tempo)

            for note in track.notes:
                midi.addNote(
                    track=i,
                    channel=track.channel,
                    pitch=note.pitch,
                    time=note.start,
                    duration=note.duration,
                    volume=note.velocity
                )

        with open(filename, "wb") as f:
            midi.writeFile(f)
