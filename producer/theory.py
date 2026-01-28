"""Music theory primitives: notes, scales, chords."""
from dataclasses import dataclass
from typing import List, Tuple
import re

# Note name to semitone offset from C
NOTE_NAMES = {
    "C": 0, "C#": 1, "Db": 1,
    "D": 2, "D#": 3, "Eb": 3,
    "E": 4, "Fb": 4, "E#": 5,
    "F": 5, "F#": 6, "Gb": 6,
    "G": 7, "G#": 8, "Ab": 8,
    "A": 9, "A#": 10, "Bb": 10,
    "B": 11, "Cb": 11, "B#": 0,
}

# Semitone to canonical note name
SEMITONE_TO_NAME = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]

# Scale definitions as semitone intervals from root
SCALES = {
    "major": [0, 2, 4, 5, 7, 9, 11],
    "minor": [0, 2, 3, 5, 7, 8, 10],
    "pentatonic_minor": [0, 3, 5, 7, 10],
    "pentatonic_major": [0, 2, 4, 7, 9],
    "dorian": [0, 2, 3, 5, 7, 9, 10],
    "blues": [0, 3, 5, 6, 7, 10],
}

# Chord definitions as semitone intervals from root
CHORDS = {
    "major": [0, 4, 7],
    "minor": [0, 3, 7],
    "major7": [0, 4, 7, 11],
    "minor7": [0, 3, 7, 10],
    "dom7": [0, 4, 7, 10],
    "dim": [0, 3, 6],
    "aug": [0, 4, 8],
}


@dataclass
class Note:
    """A musical note with MIDI number."""
    midi: int

    @classmethod
    def from_name(cls, name: str) -> "Note":
        """Create note from name like 'C4' or 'F#5'."""
        match = re.match(r"([A-G][#b]?)(-?\d+)", name)
        if not match:
            raise ValueError(f"Invalid note name: {name}")
        note_name, octave = match.groups()
        semitone = NOTE_NAMES[note_name]
        midi = (int(octave) + 1) * 12 + semitone
        return cls(midi=midi)

    @classmethod
    def from_midi(cls, midi: int) -> "Note":
        """Create note from MIDI number."""
        return cls(midi=midi)

    @property
    def name(self) -> str:
        """Get note name like 'C4'."""
        octave = (self.midi // 12) - 1
        semitone = self.midi % 12
        return f"{SEMITONE_TO_NAME[semitone]}{octave}"

    def transpose(self, semitones: int) -> "Note":
        """Return new note transposed by semitones."""
        return Note(midi=self.midi + semitones)


@dataclass
class Scale:
    """A musical scale."""
    root: str
    quality: str

    @property
    def degrees(self) -> List[int]:
        """Semitone intervals from root."""
        return SCALES[self.quality]

    @property
    def root_semitone(self) -> int:
        """Root note as semitone offset from C."""
        return NOTE_NAMES[self.root]

    def get_notes_in_octave(self, octave: int) -> List[Note]:
        """Get all scale notes in given octave."""
        base_midi = (octave + 1) * 12 + self.root_semitone
        return [Note(midi=base_midi + d) for d in self.degrees]

    def get_note(self, degree: int, octave: int) -> Note:
        """Get specific scale degree (0-indexed) in octave."""
        base_midi = (octave + 1) * 12 + self.root_semitone
        degree_in_scale = degree % len(self.degrees)
        octave_offset = degree // len(self.degrees)
        return Note(midi=base_midi + self.degrees[degree_in_scale] + (octave_offset * 12))


@dataclass
class Chord:
    """A musical chord."""
    root: str
    quality: str

    @property
    def intervals(self) -> List[int]:
        """Semitone intervals from root."""
        return CHORDS[self.quality]

    @property
    def root_semitone(self) -> int:
        """Root note as semitone offset from C."""
        return NOTE_NAMES[self.root]

    def get_notes(self, octave: int) -> List[Note]:
        """Get chord notes in given octave."""
        base_midi = (octave + 1) * 12 + self.root_semitone
        return [Note(midi=base_midi + i) for i in self.intervals]


def parse_key(key: str) -> Tuple[str, str]:
    """Parse key string like 'Cm' or 'F#' into (root, quality)."""
    match = re.match(r"([A-G][#b]?)(m)?$", key)
    if not match:
        raise ValueError(f"Invalid key: {key}")
    root, minor = match.groups()
    quality = "minor" if minor else "major"
    return root, quality
