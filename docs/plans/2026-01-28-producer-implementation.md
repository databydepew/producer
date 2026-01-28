# Producer Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a Python tool that generates multi-track MIDI files from high-level parameters (genre, tempo, key, complexity).

**Architecture:** Layered generation pipeline - genre templates define rules, track generators create patterns, arranger structures sections, MIDI writer outputs the file. Start with one genre (lo-fi) and expand.

**Tech Stack:** Python 3.9+, midiutil, pytest

---

## Task 1: Project Setup

**Files:**
- Create: `pyproject.toml`
- Create: `producer/__init__.py`
- Create: `tests/__init__.py`

**Step 1: Create pyproject.toml**

```toml
[build-system]
requires = ["setuptools>=61.0"]
build-backend = "setuptools.build_meta"

[project]
name = "producer"
version = "0.1.0"
description = "Algorithmic music generation tool"
requires-python = ">=3.9"
dependencies = [
    "midiutil>=1.2.1",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0",
]

[project.scripts]
producer = "producer.__main__:main"
```

**Step 2: Create producer/__init__.py**

```python
"""Producer: Algorithmic music generation tool."""

__version__ = "0.1.0"
```

**Step 3: Create tests/__init__.py**

```python
"""Producer test suite."""
```

**Step 4: Create virtual environment and install**

Run: `python3 -m venv .venv && source .venv/bin/activate && pip install -e ".[dev]"`
Expected: Successful installation with midiutil and pytest

**Step 5: Verify setup**

Run: `python -c "import producer; print(producer.__version__)"`
Expected: `0.1.0`

**Step 6: Commit**

```bash
git add pyproject.toml producer/__init__.py tests/__init__.py
git commit -m "feat: initial project setup with dependencies"
```

---

## Task 2: Music Theory Module

**Files:**
- Create: `producer/theory.py`
- Create: `tests/test_theory.py`

**Step 1: Write failing tests for theory module**

```python
"""Tests for music theory module."""
import pytest
from producer.theory import Note, Scale, Chord, parse_key


class TestNote:
    def test_note_from_name(self):
        assert Note.from_name("C4").midi == 60
        assert Note.from_name("A4").midi == 69

    def test_note_from_midi(self):
        assert Note.from_midi(60).name == "C4"
        assert Note.from_midi(69).name == "A4"

    def test_note_transpose(self):
        c4 = Note.from_name("C4")
        assert c4.transpose(12).midi == 72  # C5
        assert c4.transpose(-12).midi == 48  # C3


class TestScale:
    def test_minor_scale(self):
        scale = Scale("C", "minor")
        # C minor: C D Eb F G Ab Bb
        assert scale.degrees == [0, 2, 3, 5, 7, 8, 10]

    def test_major_scale(self):
        scale = Scale("C", "major")
        # C major: C D E F G A B
        assert scale.degrees == [0, 2, 4, 5, 7, 9, 11]

    def test_pentatonic_minor(self):
        scale = Scale("C", "pentatonic_minor")
        # C minor pentatonic: C Eb F G Bb
        assert scale.degrees == [0, 3, 5, 7, 10]

    def test_get_note_in_octave(self):
        scale = Scale("C", "minor")
        notes = scale.get_notes_in_octave(4)
        assert notes[0].midi == 60  # C4
        assert notes[2].midi == 63  # Eb4


class TestChord:
    def test_minor_triad(self):
        chord = Chord("C", "minor")
        assert chord.intervals == [0, 3, 7]

    def test_major_triad(self):
        chord = Chord("C", "major")
        assert chord.intervals == [0, 4, 7]

    def test_minor7(self):
        chord = Chord("C", "minor7")
        assert chord.intervals == [0, 3, 7, 10]

    def test_get_notes(self):
        chord = Chord("C", "minor")
        notes = chord.get_notes(octave=4)
        assert [n.midi for n in notes] == [60, 63, 67]


class TestParseKey:
    def test_parse_minor_key(self):
        root, quality = parse_key("Cm")
        assert root == "C"
        assert quality == "minor"

    def test_parse_major_key(self):
        root, quality = parse_key("C")
        assert root == "C"
        assert quality == "major"

    def test_parse_sharp_key(self):
        root, quality = parse_key("F#m")
        assert root == "F#"
        assert quality == "minor"

    def test_parse_flat_key(self):
        root, quality = parse_key("Bbm")
        assert root == "Bb"
        assert quality == "minor"
```

**Step 2: Run tests to verify they fail**

Run: `pytest tests/test_theory.py -v`
Expected: FAIL with import errors

**Step 3: Implement theory module**

```python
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
```

**Step 4: Run tests to verify they pass**

Run: `pytest tests/test_theory.py -v`
Expected: All tests PASS

**Step 5: Commit**

```bash
git add producer/theory.py tests/test_theory.py
git commit -m "feat: add music theory module with notes, scales, chords"
```

---

## Task 3: MIDI Writer Module

**Files:**
- Create: `producer/midi_writer.py`
- Create: `tests/test_midi_writer.py`

**Step 1: Write failing tests for MIDI writer**

```python
"""Tests for MIDI writer module."""
import os
import tempfile
import pytest
from midiutil import MIDIFile
from producer.midi_writer import MidiWriter, TrackData, NoteEvent


class TestMidiWriter:
    def test_create_empty_file(self):
        writer = MidiWriter(tempo=120)
        with tempfile.NamedTemporaryFile(suffix=".mid", delete=False) as f:
            writer.write(f.name)
            assert os.path.exists(f.name)
            assert os.path.getsize(f.name) > 0
            os.unlink(f.name)

    def test_add_track_with_notes(self):
        writer = MidiWriter(tempo=120)
        track = TrackData(
            name="Bass",
            channel=1,
            notes=[
                NoteEvent(pitch=36, start=0.0, duration=1.0, velocity=100),
                NoteEvent(pitch=38, start=1.0, duration=1.0, velocity=100),
            ]
        )
        writer.add_track(track)
        assert len(writer.tracks) == 1

    def test_write_with_multiple_tracks(self):
        writer = MidiWriter(tempo=90)
        writer.add_track(TrackData(
            name="Drums",
            channel=9,  # MIDI channel 10 (0-indexed)
            notes=[NoteEvent(pitch=36, start=0.0, duration=0.5, velocity=100)]
        ))
        writer.add_track(TrackData(
            name="Bass",
            channel=0,
            notes=[NoteEvent(pitch=36, start=0.0, duration=1.0, velocity=80)]
        ))
        with tempfile.NamedTemporaryFile(suffix=".mid", delete=False) as f:
            writer.write(f.name)
            assert os.path.exists(f.name)
            os.unlink(f.name)
```

**Step 2: Run tests to verify they fail**

Run: `pytest tests/test_midi_writer.py -v`
Expected: FAIL with import errors

**Step 3: Implement MIDI writer module**

```python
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
```

**Step 4: Run tests to verify they pass**

Run: `pytest tests/test_midi_writer.py -v`
Expected: All tests PASS

**Step 5: Commit**

```bash
git add producer/midi_writer.py tests/test_midi_writer.py
git commit -m "feat: add MIDI writer module"
```

---

## Task 4: Drum Track Generator

**Files:**
- Create: `producer/tracks/__init__.py`
- Create: `producer/tracks/drums.py`
- Create: `tests/test_tracks_drums.py`

**Step 1: Write failing tests for drum generator**

```python
"""Tests for drum track generator."""
import pytest
from producer.tracks.drums import DrumGenerator, DrumKit
from producer.midi_writer import NoteEvent


class TestDrumKit:
    def test_default_kit_has_required_sounds(self):
        kit = DrumKit()
        assert kit.kick >= 0
        assert kit.snare >= 0
        assert kit.hihat >= 0


class TestDrumGenerator:
    def test_generate_returns_notes(self):
        gen = DrumGenerator(seed=42)
        notes = gen.generate(bars=4, complexity=0.5)
        assert len(notes) > 0
        assert all(isinstance(n, NoteEvent) for n in notes)

    def test_complexity_affects_density(self):
        gen = DrumGenerator(seed=42)
        sparse = gen.generate(bars=4, complexity=0.1)
        dense = gen.generate(bars=4, complexity=0.9)
        assert len(dense) > len(sparse)

    def test_seed_reproducibility(self):
        gen1 = DrumGenerator(seed=42)
        gen2 = DrumGenerator(seed=42)
        notes1 = gen1.generate(bars=4, complexity=0.5)
        notes2 = gen2.generate(bars=4, complexity=0.5)
        assert len(notes1) == len(notes2)
        assert all(n1.pitch == n2.pitch and n1.start == n2.start
                   for n1, n2 in zip(notes1, notes2))

    def test_four_on_floor_pattern(self):
        gen = DrumGenerator(seed=42)
        notes = gen.generate_pattern("four_on_floor", bars=1)
        kicks = [n for n in notes if n.pitch == DrumKit().kick]
        # Four kicks per bar
        assert len(kicks) == 4
```

**Step 2: Run tests to verify they fail**

Run: `pytest tests/test_tracks_drums.py -v`
Expected: FAIL with import errors

**Step 3: Create tracks __init__.py**

```python
"""Track generators for different instruments."""
from producer.tracks.drums import DrumGenerator

__all__ = ["DrumGenerator"]
```

**Step 4: Implement drum generator**

```python
"""Drum pattern generator."""
from dataclasses import dataclass
from typing import List, Optional
import random
from producer.midi_writer import NoteEvent


@dataclass
class DrumKit:
    """Standard GM drum kit mapping."""
    kick: int = 36      # C1
    snare: int = 38     # D1
    hihat: int = 42     # F#1
    hihat_open: int = 46  # Bb1
    clap: int = 39      # Eb1
    rim: int = 37       # C#1
    tom_low: int = 45   # A1
    tom_mid: int = 47   # B1
    tom_high: int = 50  # D2


class DrumGenerator:
    """Generates drum patterns."""

    def __init__(self, seed: Optional[int] = None, kit: Optional[DrumKit] = None):
        self.rng = random.Random(seed)
        self.kit = kit or DrumKit()

    def generate(self, bars: int, complexity: float, swing: float = 0.0) -> List[NoteEvent]:
        """Generate drum pattern for given number of bars.

        Args:
            bars: Number of bars to generate
            complexity: 0.0 (minimal) to 1.0 (busy)
            swing: 0.0 (straight) to 1.0 (heavy swing)
        """
        notes = []
        beats_per_bar = 4
        steps_per_beat = 4  # 16th notes

        for bar in range(bars):
            bar_offset = bar * beats_per_bar

            # Kick pattern - always on 1, sometimes on 3
            notes.append(NoteEvent(
                pitch=self.kit.kick,
                start=bar_offset,
                duration=0.5,
                velocity=100
            ))
            if complexity > 0.3 or self.rng.random() < complexity:
                notes.append(NoteEvent(
                    pitch=self.kit.kick,
                    start=bar_offset + 2,
                    duration=0.5,
                    velocity=90
                ))

            # Snare on 2 and 4
            for beat in [1, 3]:
                notes.append(NoteEvent(
                    pitch=self.kit.snare,
                    start=bar_offset + beat,
                    duration=0.25,
                    velocity=100
                ))

            # Hi-hats based on complexity
            hihat_steps = int(4 + complexity * 12)  # 4 to 16 hihats per bar
            for step in range(hihat_steps):
                step_time = bar_offset + (step * beats_per_bar / hihat_steps)
                # Apply swing to off-beats
                if step % 2 == 1:
                    step_time += swing * 0.08
                # Open hihat occasionally on off-beats
                is_open = step % 2 == 1 and self.rng.random() < complexity * 0.3
                notes.append(NoteEvent(
                    pitch=self.kit.hihat_open if is_open else self.kit.hihat,
                    start=step_time,
                    duration=0.1,
                    velocity=70 + self.rng.randint(0, 20)
                ))

            # Extra kicks based on complexity
            if complexity > 0.5:
                extra_positions = [0.75, 1.5, 2.75, 3.5]
                for pos in extra_positions:
                    if self.rng.random() < (complexity - 0.5) * 2:
                        notes.append(NoteEvent(
                            pitch=self.kit.kick,
                            start=bar_offset + pos,
                            duration=0.25,
                            velocity=80
                        ))

        return notes

    def generate_pattern(self, pattern_name: str, bars: int) -> List[NoteEvent]:
        """Generate a specific named pattern."""
        if pattern_name == "four_on_floor":
            return self._four_on_floor(bars)
        raise ValueError(f"Unknown pattern: {pattern_name}")

    def _four_on_floor(self, bars: int) -> List[NoteEvent]:
        """Classic four-on-the-floor pattern."""
        notes = []
        for bar in range(bars):
            bar_offset = bar * 4
            for beat in range(4):
                notes.append(NoteEvent(
                    pitch=self.kit.kick,
                    start=bar_offset + beat,
                    duration=0.5,
                    velocity=100
                ))
                # Snare on 2 and 4
                if beat in [1, 3]:
                    notes.append(NoteEvent(
                        pitch=self.kit.snare,
                        start=bar_offset + beat,
                        duration=0.25,
                        velocity=100
                    ))
                # Hi-hat on every 8th
                for eighth in range(2):
                    notes.append(NoteEvent(
                        pitch=self.kit.hihat,
                        start=bar_offset + beat + (eighth * 0.5),
                        duration=0.1,
                        velocity=80
                    ))
        return notes
```

**Step 5: Run tests to verify they pass**

Run: `pytest tests/test_tracks_drums.py -v`
Expected: All tests PASS

**Step 6: Commit**

```bash
git add producer/tracks/__init__.py producer/tracks/drums.py tests/test_tracks_drums.py
git commit -m "feat: add drum track generator"
```

---

## Task 5: Bass Track Generator

**Files:**
- Create: `producer/tracks/bass.py`
- Modify: `producer/tracks/__init__.py`
- Create: `tests/test_tracks_bass.py`

**Step 1: Write failing tests for bass generator**

```python
"""Tests for bass track generator."""
import pytest
from producer.tracks.bass import BassGenerator
from producer.theory import Scale
from producer.midi_writer import NoteEvent


class TestBassGenerator:
    def test_generate_returns_notes(self):
        gen = BassGenerator(seed=42)
        scale = Scale("C", "minor")
        notes = gen.generate(scale=scale, bars=4, complexity=0.5)
        assert len(notes) > 0
        assert all(isinstance(n, NoteEvent) for n in notes)

    def test_notes_in_scale(self):
        gen = BassGenerator(seed=42)
        scale = Scale("C", "minor")
        notes = gen.generate(scale=scale, bars=4, complexity=0.5)
        scale_pitches = set()
        for octave in range(1, 4):
            for note in scale.get_notes_in_octave(octave):
                scale_pitches.add(note.midi)
        for note in notes:
            assert note.pitch in scale_pitches, f"Note {note.pitch} not in scale"

    def test_complexity_affects_density(self):
        gen = BassGenerator(seed=42)
        scale = Scale("C", "minor")
        sparse = gen.generate(scale=scale, bars=4, complexity=0.1)
        dense = gen.generate(scale=scale, bars=4, complexity=0.9)
        assert len(dense) > len(sparse)

    def test_seed_reproducibility(self):
        scale = Scale("C", "minor")
        gen1 = BassGenerator(seed=42)
        gen2 = BassGenerator(seed=42)
        notes1 = gen1.generate(scale=scale, bars=4, complexity=0.5)
        notes2 = gen2.generate(scale=scale, bars=4, complexity=0.5)
        assert len(notes1) == len(notes2)
```

**Step 2: Run tests to verify they fail**

Run: `pytest tests/test_tracks_bass.py -v`
Expected: FAIL with import errors

**Step 3: Implement bass generator**

```python
"""Bass line generator."""
from typing import List, Optional
import random
from producer.theory import Scale, Note
from producer.midi_writer import NoteEvent


class BassGenerator:
    """Generates bass lines following a scale."""

    def __init__(self, seed: Optional[int] = None, octave: int = 2):
        self.rng = random.Random(seed)
        self.octave = octave

    def generate(self, scale: Scale, bars: int, complexity: float) -> List[NoteEvent]:
        """Generate bass line for given number of bars.

        Args:
            scale: Scale to use for note selection
            bars: Number of bars to generate
            complexity: 0.0 (whole notes) to 1.0 (busy 16ths)
        """
        notes = []
        beats_per_bar = 4
        scale_notes = scale.get_notes_in_octave(self.octave)

        # Determine note density based on complexity
        if complexity < 0.3:
            pattern = [0, 2]  # Half notes
            duration = 2.0
        elif complexity < 0.6:
            pattern = [0, 1, 2, 3]  # Quarter notes
            duration = 1.0
        else:
            pattern = [i * 0.5 for i in range(8)]  # 8th notes
            duration = 0.5

        current_degree = 0  # Start on root

        for bar in range(bars):
            bar_offset = bar * beats_per_bar

            for beat_offset in pattern:
                # Decide next note - usually stay close, sometimes jump
                if self.rng.random() < 0.7:
                    # Step motion
                    step = self.rng.choice([-1, 1])
                    current_degree = (current_degree + step) % len(scale_notes)
                else:
                    # Jump to a chord tone (root, 3rd, 5th)
                    current_degree = self.rng.choice([0, 2, 4]) % len(scale_notes)

                note = scale_notes[current_degree]

                # Add some velocity variation
                velocity = 80 + self.rng.randint(0, 20)

                # Occasionally skip notes at higher complexity for groove
                if complexity > 0.5 and self.rng.random() < 0.15:
                    continue

                notes.append(NoteEvent(
                    pitch=note.midi,
                    start=bar_offset + beat_offset,
                    duration=duration * 0.9,  # Slight gap between notes
                    velocity=velocity
                ))

        return notes
```

**Step 4: Update tracks __init__.py**

```python
"""Track generators for different instruments."""
from producer.tracks.drums import DrumGenerator
from producer.tracks.bass import BassGenerator

__all__ = ["DrumGenerator", "BassGenerator"]
```

**Step 5: Run tests to verify they pass**

Run: `pytest tests/test_tracks_bass.py -v`
Expected: All tests PASS

**Step 6: Commit**

```bash
git add producer/tracks/bass.py producer/tracks/__init__.py tests/test_tracks_bass.py
git commit -m "feat: add bass track generator"
```

---

## Task 6: Chord Track Generator

**Files:**
- Create: `producer/tracks/chords.py`
- Modify: `producer/tracks/__init__.py`
- Create: `tests/test_tracks_chords.py`

**Step 1: Write failing tests for chord generator**

```python
"""Tests for chord track generator."""
import pytest
from producer.tracks.chords import ChordGenerator, ChordProgression
from producer.theory import Scale
from producer.midi_writer import NoteEvent


class TestChordProgression:
    def test_common_progressions_exist(self):
        assert "i-iv-v-i" in ChordProgression.PROGRESSIONS
        assert "i-vi-iv-v" in ChordProgression.PROGRESSIONS

    def test_get_progression_returns_degrees(self):
        prog = ChordProgression.get("i-iv-v-i")
        assert prog == [0, 3, 4, 0]


class TestChordGenerator:
    def test_generate_returns_notes(self):
        gen = ChordGenerator(seed=42)
        scale = Scale("C", "minor")
        notes = gen.generate(scale=scale, bars=4, complexity=0.5)
        assert len(notes) > 0
        assert all(isinstance(n, NoteEvent) for n in notes)

    def test_generates_triads(self):
        gen = ChordGenerator(seed=42)
        scale = Scale("C", "minor")
        notes = gen.generate(scale=scale, bars=4, complexity=0.5)
        # Group notes by start time
        by_time = {}
        for n in notes:
            by_time.setdefault(n.start, []).append(n)
        # Each chord should have 3+ notes
        for time, chord_notes in by_time.items():
            assert len(chord_notes) >= 3

    def test_seed_reproducibility(self):
        scale = Scale("C", "minor")
        gen1 = ChordGenerator(seed=42)
        gen2 = ChordGenerator(seed=42)
        notes1 = gen1.generate(scale=scale, bars=4, complexity=0.5)
        notes2 = gen2.generate(scale=scale, bars=4, complexity=0.5)
        assert len(notes1) == len(notes2)
```

**Step 2: Run tests to verify they fail**

Run: `pytest tests/test_tracks_chords.py -v`
Expected: FAIL with import errors

**Step 3: Implement chord generator**

```python
"""Chord/pad generator."""
from typing import List, Optional, Dict
import random
from producer.theory import Scale, Chord, Note, CHORDS
from producer.midi_writer import NoteEvent


class ChordProgression:
    """Common chord progressions."""

    # Progressions as scale degrees (0-indexed)
    PROGRESSIONS: Dict[str, List[int]] = {
        "i-iv-v-i": [0, 3, 4, 0],
        "i-vi-iv-v": [0, 5, 3, 4],
        "i-v-vi-iv": [0, 4, 5, 3],
        "i-iv-vi-v": [0, 3, 5, 4],
        "ii-v-i": [1, 4, 0],
        "i-iv": [0, 3],
    }

    @classmethod
    def get(cls, name: str) -> List[int]:
        """Get progression by name."""
        return cls.PROGRESSIONS[name]

    @classmethod
    def random(cls, rng: random.Random) -> List[int]:
        """Get a random progression."""
        return rng.choice(list(cls.PROGRESSIONS.values()))


class ChordGenerator:
    """Generates chord progressions and voicings."""

    def __init__(self, seed: Optional[int] = None, octave: int = 4):
        self.rng = random.Random(seed)
        self.octave = octave

    def generate(
        self,
        scale: Scale,
        bars: int,
        complexity: float,
        progression: Optional[str] = None
    ) -> List[NoteEvent]:
        """Generate chord track for given number of bars.

        Args:
            scale: Scale to derive chords from
            bars: Number of bars to generate
            complexity: 0.0 (whole notes) to 1.0 (arpeggiated)
            progression: Optional specific progression name
        """
        notes = []
        beats_per_bar = 4

        # Get or generate progression
        if progression:
            prog = ChordProgression.get(progression)
        else:
            prog = ChordProgression.random(self.rng)

        # Determine rhythm based on complexity
        if complexity < 0.3:
            chord_duration = 4.0  # Whole bar
            hits_per_bar = 1
        elif complexity < 0.6:
            chord_duration = 2.0  # Half bar
            hits_per_bar = 2
        else:
            chord_duration = 1.0  # Quarter notes
            hits_per_bar = 4

        scale_notes = scale.get_notes_in_octave(self.octave)

        for bar in range(bars):
            bar_offset = bar * beats_per_bar
            # Cycle through progression
            degree = prog[bar % len(prog)]

            # Build chord on this scale degree
            root_note = scale_notes[degree % len(scale_notes)]

            # Determine chord quality based on scale degree
            # In minor: i=minor, ii=dim, III=major, iv=minor, v=minor, VI=major, VII=major
            if scale.quality == "minor":
                quality_map = ["minor", "dim", "major", "minor", "minor", "major", "major"]
            else:
                quality_map = ["major", "minor", "minor", "major", "major", "minor", "dim"]

            chord_quality = quality_map[degree % 7]

            # Add 7th sometimes for complexity
            if complexity > 0.5 and self.rng.random() < 0.5:
                chord_quality = chord_quality + "7" if chord_quality + "7" in CHORDS else chord_quality

            chord = Chord(scale.root, chord_quality)
            intervals = chord.intervals

            for hit in range(hits_per_bar):
                hit_offset = bar_offset + (hit * chord_duration)

                # Voice the chord
                for i, interval in enumerate(intervals):
                    pitch = root_note.midi + interval

                    # Add some velocity variation
                    velocity = 70 + self.rng.randint(0, 20)

                    # Stagger notes slightly at high complexity for realism
                    time_offset = 0
                    if complexity > 0.7:
                        time_offset = i * 0.02

                    notes.append(NoteEvent(
                        pitch=pitch,
                        start=hit_offset + time_offset,
                        duration=chord_duration * 0.95,
                        velocity=velocity
                    ))

        return notes
```

**Step 4: Update tracks __init__.py**

```python
"""Track generators for different instruments."""
from producer.tracks.drums import DrumGenerator
from producer.tracks.bass import BassGenerator
from producer.tracks.chords import ChordGenerator

__all__ = ["DrumGenerator", "BassGenerator", "ChordGenerator"]
```

**Step 5: Run tests to verify they pass**

Run: `pytest tests/test_tracks_chords.py -v`
Expected: All tests PASS

**Step 6: Commit**

```bash
git add producer/tracks/chords.py producer/tracks/__init__.py tests/test_tracks_chords.py
git commit -m "feat: add chord track generator"
```

---

## Task 7: Melody Track Generator

**Files:**
- Create: `producer/tracks/melody.py`
- Modify: `producer/tracks/__init__.py`
- Create: `tests/test_tracks_melody.py`

**Step 1: Write failing tests for melody generator**

```python
"""Tests for melody track generator."""
import pytest
from producer.tracks.melody import MelodyGenerator
from producer.theory import Scale
from producer.midi_writer import NoteEvent


class TestMelodyGenerator:
    def test_generate_returns_notes(self):
        gen = MelodyGenerator(seed=42)
        scale = Scale("C", "minor")
        notes = gen.generate(scale=scale, bars=4, complexity=0.5)
        assert len(notes) > 0
        assert all(isinstance(n, NoteEvent) for n in notes)

    def test_notes_in_scale(self):
        gen = MelodyGenerator(seed=42)
        scale = Scale("C", "pentatonic_minor")
        notes = gen.generate(scale=scale, bars=4, complexity=0.5)
        scale_pitches = set()
        for octave in range(3, 6):
            for note in scale.get_notes_in_octave(octave):
                scale_pitches.add(note.midi)
        for note in notes:
            assert note.pitch in scale_pitches, f"Note {note.pitch} not in scale"

    def test_complexity_affects_density(self):
        gen = MelodyGenerator(seed=42)
        scale = Scale("C", "minor")
        sparse = gen.generate(scale=scale, bars=4, complexity=0.1)
        dense = gen.generate(scale=scale, bars=4, complexity=0.9)
        assert len(dense) > len(sparse)

    def test_seed_reproducibility(self):
        scale = Scale("C", "minor")
        gen1 = MelodyGenerator(seed=42)
        gen2 = MelodyGenerator(seed=42)
        notes1 = gen1.generate(scale=scale, bars=4, complexity=0.5)
        notes2 = gen2.generate(scale=scale, bars=4, complexity=0.5)
        assert len(notes1) == len(notes2)
```

**Step 2: Run tests to verify they fail**

Run: `pytest tests/test_tracks_melody.py -v`
Expected: FAIL with import errors

**Step 3: Implement melody generator**

```python
"""Melody generator."""
from typing import List, Optional
import random
from producer.theory import Scale
from producer.midi_writer import NoteEvent


class MelodyGenerator:
    """Generates melodic lines following a scale."""

    def __init__(self, seed: Optional[int] = None, octave: int = 4):
        self.rng = random.Random(seed)
        self.octave = octave

    def generate(self, scale: Scale, bars: int, complexity: float) -> List[NoteEvent]:
        """Generate melody for given number of bars.

        Args:
            scale: Scale to use for note selection
            bars: Number of bars to generate
            complexity: 0.0 (sparse) to 1.0 (busy)
        """
        notes = []
        beats_per_bar = 4
        total_beats = bars * beats_per_bar

        # Build pool of available notes across octaves
        note_pool = []
        for oct in range(self.octave, self.octave + 2):
            note_pool.extend(scale.get_notes_in_octave(oct))

        # Determine note density and rhythm
        notes_per_bar = int(2 + complexity * 6)  # 2 to 8 notes per bar
        current_index = len(note_pool) // 2  # Start in middle

        current_beat = 0
        while current_beat < total_beats:
            # Determine note duration based on complexity
            if complexity < 0.3:
                duration_choices = [2.0, 1.0]
            elif complexity < 0.6:
                duration_choices = [1.0, 0.5, 0.5]
            else:
                duration_choices = [0.5, 0.25, 0.25, 0.5]

            duration = self.rng.choice(duration_choices)

            # Rest sometimes
            if self.rng.random() < 0.2:
                current_beat += duration
                continue

            # Choose next note - prefer stepwise motion
            if self.rng.random() < 0.7:
                # Step up or down
                step = self.rng.choice([-1, 1])
                current_index = max(0, min(len(note_pool) - 1, current_index + step))
            elif self.rng.random() < 0.5:
                # Small leap (2-3 scale degrees)
                leap = self.rng.choice([-3, -2, 2, 3])
                current_index = max(0, min(len(note_pool) - 1, current_index + leap))
            # else: repeat same note

            note = note_pool[current_index]
            velocity = 75 + self.rng.randint(0, 25)

            notes.append(NoteEvent(
                pitch=note.midi,
                start=current_beat,
                duration=duration * 0.9,
                velocity=velocity
            ))

            current_beat += duration

        return notes
```

**Step 4: Update tracks __init__.py**

```python
"""Track generators for different instruments."""
from producer.tracks.drums import DrumGenerator
from producer.tracks.bass import BassGenerator
from producer.tracks.chords import ChordGenerator
from producer.tracks.melody import MelodyGenerator

__all__ = ["DrumGenerator", "BassGenerator", "ChordGenerator", "MelodyGenerator"]
```

**Step 5: Run tests to verify they pass**

Run: `pytest tests/test_tracks_melody.py -v`
Expected: All tests PASS

**Step 6: Commit**

```bash
git add producer/tracks/melody.py producer/tracks/__init__.py tests/test_tracks_melody.py
git commit -m "feat: add melody track generator"
```

---

## Task 8: Genre Base Class and Lo-Fi Genre

**Files:**
- Create: `producer/genres/__init__.py`
- Create: `producer/genres/base.py`
- Create: `producer/genres/lofi.py`
- Create: `tests/test_genres.py`

**Step 1: Write failing tests for genres**

```python
"""Tests for genre templates."""
import pytest
from producer.genres import get_genre, list_genres
from producer.genres.base import Genre
from producer.genres.lofi import LofiGenre


class TestGenreRegistry:
    def test_list_genres(self):
        genres = list_genres()
        assert "lo-fi" in genres

    def test_get_genre(self):
        genre = get_genre("lo-fi")
        assert isinstance(genre, Genre)


class TestLofiGenre:
    def test_has_required_attributes(self):
        genre = LofiGenre()
        assert genre.name == "lo-fi"
        assert genre.default_tempo > 0
        assert genre.default_scale is not None

    def test_generate_tracks(self):
        genre = LofiGenre()
        tracks = genre.generate_tracks(
            bars=4,
            complexity=0.5,
            seed=42
        )
        assert len(tracks) > 0
        # Should have drums, bass, chords, melody
        track_names = [t.name.lower() for t in tracks]
        assert any("drum" in n for n in track_names)
        assert any("bass" in n for n in track_names)
```

**Step 2: Run tests to verify they fail**

Run: `pytest tests/test_genres.py -v`
Expected: FAIL with import errors

**Step 3: Create genres __init__.py**

```python
"""Genre templates registry."""
from typing import Dict, List, Type
from producer.genres.base import Genre

_REGISTRY: Dict[str, Type[Genre]] = {}


def register(name: str):
    """Decorator to register a genre."""
    def decorator(cls: Type[Genre]):
        _REGISTRY[name] = cls
        return cls
    return decorator


def get_genre(name: str) -> Genre:
    """Get a genre instance by name."""
    if name not in _REGISTRY:
        raise ValueError(f"Unknown genre: {name}. Available: {list(_REGISTRY.keys())}")
    return _REGISTRY[name]()


def list_genres() -> List[str]:
    """List all available genre names."""
    return list(_REGISTRY.keys())


# Import genres to trigger registration
from producer.genres import lofi  # noqa: F401, E402
```

**Step 4: Create base genre class**

```python
"""Base genre template class."""
from abc import ABC, abstractmethod
from typing import List, Optional
from producer.theory import Scale
from producer.midi_writer import TrackData


class Genre(ABC):
    """Base class for genre templates."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Genre name."""
        pass

    @property
    @abstractmethod
    def default_tempo(self) -> int:
        """Default tempo in BPM."""
        pass

    @property
    @abstractmethod
    def default_scale(self) -> str:
        """Default scale quality (e.g., 'minor', 'pentatonic_minor')."""
        pass

    @property
    def swing(self) -> float:
        """Swing amount 0.0-1.0."""
        return 0.0

    @abstractmethod
    def generate_tracks(
        self,
        bars: int,
        complexity: float,
        seed: Optional[int] = None,
        root: str = "C",
        scale_quality: Optional[str] = None,
    ) -> List[TrackData]:
        """Generate all tracks for this genre.

        Args:
            bars: Number of bars to generate
            complexity: 0.0 to 1.0
            seed: Random seed for reproducibility
            root: Root note (e.g., 'C', 'F#')
            scale_quality: Override default scale quality
        """
        pass
```

**Step 5: Create lo-fi genre**

```python
"""Lo-fi hip hop genre template."""
from typing import List, Optional
from producer.genres import register
from producer.genres.base import Genre
from producer.theory import Scale
from producer.midi_writer import TrackData
from producer.tracks import DrumGenerator, BassGenerator, ChordGenerator, MelodyGenerator


@register("lo-fi")
class LofiGenre(Genre):
    """Lo-fi hip hop: chill beats, jazzy chords, simple melodies."""

    @property
    def name(self) -> str:
        return "lo-fi"

    @property
    def default_tempo(self) -> int:
        return 75

    @property
    def default_scale(self) -> str:
        return "pentatonic_minor"

    @property
    def swing(self) -> float:
        return 0.3

    def generate_tracks(
        self,
        bars: int,
        complexity: float,
        seed: Optional[int] = None,
        root: str = "C",
        scale_quality: Optional[str] = None,
    ) -> List[TrackData]:
        tracks = []
        quality = scale_quality or self.default_scale
        scale = Scale(root, quality)

        # Drums - channel 9 (10 in 1-indexed)
        drum_gen = DrumGenerator(seed=seed)
        drum_notes = drum_gen.generate(bars=bars, complexity=complexity * 0.7, swing=self.swing)
        tracks.append(TrackData(name="Drums", channel=9, notes=drum_notes))

        # Bass - channel 0
        bass_gen = BassGenerator(seed=seed, octave=2)
        bass_notes = bass_gen.generate(scale=scale, bars=bars, complexity=complexity * 0.6)
        tracks.append(TrackData(name="Bass", channel=0, notes=bass_notes))

        # Chords - channel 1
        chord_gen = ChordGenerator(seed=seed, octave=4)
        chord_notes = chord_gen.generate(scale=scale, bars=bars, complexity=complexity * 0.4)
        tracks.append(TrackData(name="Chords", channel=1, notes=chord_notes))

        # Melody - channel 2
        melody_gen = MelodyGenerator(seed=seed, octave=5)
        melody_notes = melody_gen.generate(scale=scale, bars=bars, complexity=complexity * 0.5)
        tracks.append(TrackData(name="Melody", channel=2, notes=melody_notes))

        return tracks
```

**Step 6: Run tests to verify they pass**

Run: `pytest tests/test_genres.py -v`
Expected: All tests PASS

**Step 7: Commit**

```bash
git add producer/genres/__init__.py producer/genres/base.py producer/genres/lofi.py tests/test_genres.py
git commit -m "feat: add genre system with lo-fi template"
```

---

## Task 9: Arranger Module

**Files:**
- Create: `producer/arranger.py`
- Create: `tests/test_arranger.py`

**Step 1: Write failing tests for arranger**

```python
"""Tests for song arranger."""
import pytest
from producer.arranger import Arranger, Section
from producer.midi_writer import TrackData, NoteEvent


class TestSection:
    def test_section_has_name_and_bars(self):
        section = Section(name="intro", bars=8, tracks=["drums"])
        assert section.name == "intro"
        assert section.bars == 8
        assert "drums" in section.tracks


class TestArranger:
    def test_create_structure(self):
        arranger = Arranger(total_bars=32)
        sections = arranger.create_structure()
        assert len(sections) > 0
        total = sum(s.bars for s in sections)
        assert total == 32

    def test_apply_arrangement(self):
        # Create simple test tracks
        drum_track = TrackData(
            name="Drums",
            channel=9,
            notes=[NoteEvent(pitch=36, start=float(i), duration=0.5, velocity=100)
                   for i in range(32)]
        )
        bass_track = TrackData(
            name="Bass",
            channel=0,
            notes=[NoteEvent(pitch=36, start=float(i), duration=1.0, velocity=80)
                   for i in range(32)]
        )

        arranger = Arranger(total_bars=32)
        arranged = arranger.apply_arrangement([drum_track, bass_track])

        # Should still have same number of tracks
        assert len(arranged) == 2
        # Notes may be filtered based on sections
        assert all(isinstance(t, TrackData) for t in arranged)
```

**Step 2: Run tests to verify they fail**

Run: `pytest tests/test_arranger.py -v`
Expected: FAIL with import errors

**Step 3: Implement arranger**

```python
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
```

**Step 4: Run tests to verify they pass**

Run: `pytest tests/test_arranger.py -v`
Expected: All tests PASS

**Step 5: Commit**

```bash
git add producer/arranger.py tests/test_arranger.py
git commit -m "feat: add arranger for song structure"
```

---

## Task 10: Main Generator and Public API

**Files:**
- Create: `producer/generator.py`
- Modify: `producer/__init__.py`
- Create: `tests/test_generator.py`

**Step 1: Write failing tests for generator**

```python
"""Tests for main generator."""
import os
import tempfile
import pytest
from producer import generate


class TestGenerate:
    def test_generate_creates_file(self):
        with tempfile.NamedTemporaryFile(suffix=".mid", delete=False) as f:
            generate(
                output=f.name,
                genre="lo-fi",
                tempo=85,
                key="Cm",
                duration=30,
                complexity=0.5,
                seed=42
            )
            assert os.path.exists(f.name)
            assert os.path.getsize(f.name) > 0
            os.unlink(f.name)

    def test_seed_reproducibility(self):
        with tempfile.NamedTemporaryFile(suffix=".mid", delete=False) as f1:
            with tempfile.NamedTemporaryFile(suffix=".mid", delete=False) as f2:
                generate(output=f1.name, genre="lo-fi", tempo=85,
                         key="Cm", duration=30, seed=42)
                generate(output=f2.name, genre="lo-fi", tempo=85,
                         key="Cm", duration=30, seed=42)

                # Files should be identical
                with open(f1.name, "rb") as a, open(f2.name, "rb") as b:
                    assert a.read() == b.read()

                os.unlink(f1.name)
                os.unlink(f2.name)

    def test_invalid_genre_raises(self):
        with pytest.raises(ValueError, match="Unknown genre"):
            generate(output="test.mid", genre="nonexistent")

    def test_complexity_bounds(self):
        # Should not raise
        with tempfile.NamedTemporaryFile(suffix=".mid", delete=False) as f:
            generate(output=f.name, genre="lo-fi", complexity=0.0, duration=10)
            os.unlink(f.name)
        with tempfile.NamedTemporaryFile(suffix=".mid", delete=False) as f:
            generate(output=f.name, genre="lo-fi", complexity=1.0, duration=10)
            os.unlink(f.name)
```

**Step 2: Run tests to verify they fail**

Run: `pytest tests/test_generator.py -v`
Expected: FAIL with import errors

**Step 3: Implement generator**

```python
"""Main song generator orchestration."""
from typing import Optional
from producer.theory import parse_key
from producer.genres import get_genre
from producer.arranger import Arranger
from producer.midi_writer import MidiWriter


def generate(
    output: str,
    genre: str = "lo-fi",
    tempo: Optional[int] = None,
    key: str = "Cm",
    duration: int = 120,
    complexity: float = 0.5,
    seed: Optional[int] = None,
) -> None:
    """Generate a song and write to MIDI file.

    Args:
        output: Output file path (.mid)
        genre: Genre name (e.g., 'lo-fi', 'house')
        tempo: BPM (uses genre default if not specified)
        key: Key signature (e.g., 'Cm', 'F#', 'Bb')
        duration: Song duration in seconds
        complexity: 0.0 (minimal) to 1.0 (busy)
        seed: Random seed for reproducibility
    """
    # Validate complexity
    complexity = max(0.0, min(1.0, complexity))

    # Get genre template
    genre_template = get_genre(genre)

    # Use genre default tempo if not specified
    actual_tempo = tempo or genre_template.default_tempo

    # Parse key
    root, quality = parse_key(key)

    # Calculate bars from duration
    # bars = (duration_seconds * tempo_bpm) / (beats_per_bar * seconds_per_minute)
    beats_per_bar = 4
    total_beats = (duration * actual_tempo) / 60
    total_bars = int(total_beats / beats_per_bar)
    total_bars = max(4, total_bars)  # Minimum 4 bars

    # Generate tracks from genre
    tracks = genre_template.generate_tracks(
        bars=total_bars,
        complexity=complexity,
        seed=seed,
        root=root,
        scale_quality=None,  # Use genre default
    )

    # Apply arrangement
    arranger = Arranger(total_bars=total_bars, seed=seed)
    arranged_tracks = arranger.apply_arrangement(tracks)

    # Write MIDI file
    writer = MidiWriter(tempo=actual_tempo)
    for track in arranged_tracks:
        writer.add_track(track)
    writer.write(output)
```

**Step 4: Update producer/__init__.py**

```python
"""Producer: Algorithmic music generation tool."""

__version__ = "0.1.0"

from producer.generator import generate

__all__ = ["generate", "__version__"]
```

**Step 5: Run tests to verify they pass**

Run: `pytest tests/test_generator.py -v`
Expected: All tests PASS

**Step 6: Commit**

```bash
git add producer/generator.py producer/__init__.py tests/test_generator.py
git commit -m "feat: add main generator and public API"
```

---

## Task 11: CLI Interface

**Files:**
- Create: `producer/__main__.py`
- Create: `tests/test_cli.py`

**Step 1: Write failing tests for CLI**

```python
"""Tests for CLI interface."""
import os
import tempfile
import subprocess
import sys


class TestCLI:
    def test_cli_generates_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            output = os.path.join(tmpdir, "test.mid")
            result = subprocess.run(
                [sys.executable, "-m", "producer",
                 "--genre", "lo-fi",
                 "--tempo", "85",
                 "--key", "Cm",
                 "--duration", "10",
                 "-o", output],
                capture_output=True,
                text=True
            )
            assert result.returncode == 0
            assert os.path.exists(output)

    def test_cli_help(self):
        result = subprocess.run(
            [sys.executable, "-m", "producer", "--help"],
            capture_output=True,
            text=True
        )
        assert result.returncode == 0
        assert "genre" in result.stdout.lower()
```

**Step 2: Run tests to verify they fail**

Run: `pytest tests/test_cli.py -v`
Expected: FAIL (module not runnable)

**Step 3: Implement CLI**

```python
"""Command-line interface for producer."""
import argparse
import sys
from producer import generate
from producer.genres import list_genres


def main():
    parser = argparse.ArgumentParser(
        description="Generate algorithmic music as MIDI files."
    )
    parser.add_argument(
        "-o", "--output",
        default="output.mid",
        help="Output MIDI file path (default: output.mid)"
    )
    parser.add_argument(
        "--genre",
        default="lo-fi",
        choices=list_genres(),
        help="Music genre (default: lo-fi)"
    )
    parser.add_argument(
        "--tempo",
        type=int,
        default=None,
        help="Tempo in BPM (uses genre default if not specified)"
    )
    parser.add_argument(
        "--key",
        default="Cm",
        help="Key signature, e.g., Cm, F#, Bb (default: Cm)"
    )
    parser.add_argument(
        "--duration",
        type=int,
        default=120,
        help="Song duration in seconds (default: 120)"
    )
    parser.add_argument(
        "--complexity",
        type=float,
        default=0.5,
        help="Complexity 0.0-1.0 (default: 0.5)"
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Random seed for reproducibility"
    )

    args = parser.parse_args()

    try:
        generate(
            output=args.output,
            genre=args.genre,
            tempo=args.tempo,
            key=args.key,
            duration=args.duration,
            complexity=args.complexity,
            seed=args.seed,
        )
        print(f"Generated: {args.output}")
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
```

**Step 4: Run tests to verify they pass**

Run: `pytest tests/test_cli.py -v`
Expected: All tests PASS

**Step 5: Commit**

```bash
git add producer/__main__.py tests/test_cli.py
git commit -m "feat: add CLI interface"
```

---

## Task 12: Additional Genres (House, Synthwave, Ambient, Jazz)

**Files:**
- Create: `producer/genres/house.py`
- Create: `producer/genres/synthwave.py`
- Create: `producer/genres/ambient.py`
- Create: `producer/genres/jazz.py`
- Modify: `producer/genres/__init__.py`
- Create: `tests/test_all_genres.py`

**Step 1: Write tests for all genres**

```python
"""Tests for all genre implementations."""
import os
import tempfile
import pytest
from producer import generate
from producer.genres import list_genres, get_genre


class TestAllGenres:
    @pytest.mark.parametrize("genre_name", ["lo-fi", "house", "synthwave", "ambient", "jazz"])
    def test_genre_generates_valid_output(self, genre_name):
        with tempfile.NamedTemporaryFile(suffix=".mid", delete=False) as f:
            generate(
                output=f.name,
                genre=genre_name,
                duration=10,
                complexity=0.5,
                seed=42
            )
            assert os.path.exists(f.name)
            assert os.path.getsize(f.name) > 0
            os.unlink(f.name)

    def test_all_genres_registered(self):
        genres = list_genres()
        expected = ["lo-fi", "house", "synthwave", "ambient", "jazz"]
        for g in expected:
            assert g in genres
```

**Step 2: Run tests to verify they fail**

Run: `pytest tests/test_all_genres.py -v`
Expected: FAIL (missing genres)

**Step 3: Implement house genre**

```python
"""House genre template."""
from typing import List, Optional
from producer.genres import register
from producer.genres.base import Genre
from producer.theory import Scale
from producer.midi_writer import TrackData
from producer.tracks import DrumGenerator, BassGenerator, ChordGenerator, MelodyGenerator


@register("house")
class HouseGenre(Genre):
    """House: four-on-the-floor drums, driving basslines."""

    @property
    def name(self) -> str:
        return "house"

    @property
    def default_tempo(self) -> int:
        return 124

    @property
    def default_scale(self) -> str:
        return "minor"

    def generate_tracks(
        self,
        bars: int,
        complexity: float,
        seed: Optional[int] = None,
        root: str = "C",
        scale_quality: Optional[str] = None,
    ) -> List[TrackData]:
        tracks = []
        quality = scale_quality or self.default_scale
        scale = Scale(root, quality)

        # Drums - four on the floor
        drum_gen = DrumGenerator(seed=seed)
        drum_notes = drum_gen.generate_pattern("four_on_floor", bars=bars)
        tracks.append(TrackData(name="Drums", channel=9, notes=drum_notes))

        # Driving bass
        bass_gen = BassGenerator(seed=seed, octave=2)
        bass_notes = bass_gen.generate(scale=scale, bars=bars, complexity=0.7)
        tracks.append(TrackData(name="Bass", channel=0, notes=bass_notes))

        # Stabs/chords
        chord_gen = ChordGenerator(seed=seed, octave=4)
        chord_notes = chord_gen.generate(scale=scale, bars=bars, complexity=complexity * 0.6)
        tracks.append(TrackData(name="Chords", channel=1, notes=chord_notes))

        # Simple melody/hook
        melody_gen = MelodyGenerator(seed=seed, octave=5)
        melody_notes = melody_gen.generate(scale=scale, bars=bars, complexity=complexity * 0.4)
        tracks.append(TrackData(name="Melody", channel=2, notes=melody_notes))

        return tracks
```

**Step 4: Implement synthwave genre**

```python
"""Synthwave genre template."""
from typing import List, Optional
from producer.genres import register
from producer.genres.base import Genre
from producer.theory import Scale
from producer.midi_writer import TrackData
from producer.tracks import DrumGenerator, BassGenerator, ChordGenerator, MelodyGenerator


@register("synthwave")
class SynthwaveGenre(Genre):
    """Synthwave: arpeggiated synths, retro drums."""

    @property
    def name(self) -> str:
        return "synthwave"

    @property
    def default_tempo(self) -> int:
        return 110

    @property
    def default_scale(self) -> str:
        return "minor"

    def generate_tracks(
        self,
        bars: int,
        complexity: float,
        seed: Optional[int] = None,
        root: str = "C",
        scale_quality: Optional[str] = None,
    ) -> List[TrackData]:
        tracks = []
        quality = scale_quality or self.default_scale
        scale = Scale(root, quality)

        # Retro drums
        drum_gen = DrumGenerator(seed=seed)
        drum_notes = drum_gen.generate(bars=bars, complexity=complexity * 0.6, swing=0.0)
        tracks.append(TrackData(name="Drums", channel=9, notes=drum_notes))

        # Synth bass
        bass_gen = BassGenerator(seed=seed, octave=2)
        bass_notes = bass_gen.generate(scale=scale, bars=bars, complexity=0.6)
        tracks.append(TrackData(name="Bass", channel=0, notes=bass_notes))

        # Arpeggiated chords (high complexity for arp effect)
        chord_gen = ChordGenerator(seed=seed, octave=4)
        chord_notes = chord_gen.generate(scale=scale, bars=bars, complexity=0.8)
        tracks.append(TrackData(name="Chords", channel=1, notes=chord_notes))

        # Lead melody
        melody_gen = MelodyGenerator(seed=seed, octave=5)
        melody_notes = melody_gen.generate(scale=scale, bars=bars, complexity=complexity * 0.7)
        tracks.append(TrackData(name="Melody", channel=2, notes=melody_notes))

        return tracks
```

**Step 5: Implement ambient genre**

```python
"""Ambient genre template."""
from typing import List, Optional
from producer.genres import register
from producer.genres.base import Genre
from producer.theory import Scale
from producer.midi_writer import TrackData
from producer.tracks import ChordGenerator, MelodyGenerator


@register("ambient")
class AmbientGenre(Genre):
    """Ambient: sparse, atmospheric pads and textures."""

    @property
    def name(self) -> str:
        return "ambient"

    @property
    def default_tempo(self) -> int:
        return 60

    @property
    def default_scale(self) -> str:
        return "major"

    def generate_tracks(
        self,
        bars: int,
        complexity: float,
        seed: Optional[int] = None,
        root: str = "C",
        scale_quality: Optional[str] = None,
    ) -> List[TrackData]:
        tracks = []
        quality = scale_quality or self.default_scale
        scale = Scale(root, quality)

        # No drums for ambient

        # Long pad chords
        chord_gen = ChordGenerator(seed=seed, octave=3)
        chord_notes = chord_gen.generate(scale=scale, bars=bars, complexity=0.1)
        tracks.append(TrackData(name="Chords", channel=1, notes=chord_notes))

        # Sparse high melody
        melody_gen = MelodyGenerator(seed=seed, octave=5)
        melody_notes = melody_gen.generate(scale=scale, bars=bars, complexity=complexity * 0.3)
        tracks.append(TrackData(name="Melody", channel=2, notes=melody_notes))

        return tracks
```

**Step 6: Implement jazz genre**

```python
"""Jazz genre template."""
from typing import List, Optional
from producer.genres import register
from producer.genres.base import Genre
from producer.theory import Scale
from producer.midi_writer import TrackData
from producer.tracks import DrumGenerator, BassGenerator, ChordGenerator, MelodyGenerator


@register("jazz")
class JazzGenre(Genre):
    """Jazz: swing rhythms, extended chords, walking bass."""

    @property
    def name(self) -> str:
        return "jazz"

    @property
    def default_tempo(self) -> int:
        return 130

    @property
    def default_scale(self) -> str:
        return "dorian"

    @property
    def swing(self) -> float:
        return 0.6

    def generate_tracks(
        self,
        bars: int,
        complexity: float,
        seed: Optional[int] = None,
        root: str = "C",
        scale_quality: Optional[str] = None,
    ) -> List[TrackData]:
        tracks = []
        quality = scale_quality or self.default_scale
        scale = Scale(root, quality)

        # Swing drums
        drum_gen = DrumGenerator(seed=seed)
        drum_notes = drum_gen.generate(bars=bars, complexity=complexity * 0.5, swing=self.swing)
        tracks.append(TrackData(name="Drums", channel=9, notes=drum_notes))

        # Walking bass
        bass_gen = BassGenerator(seed=seed, octave=2)
        bass_notes = bass_gen.generate(scale=scale, bars=bars, complexity=0.6)
        tracks.append(TrackData(name="Bass", channel=0, notes=bass_notes))

        # Jazzy chords (ii-V-I progression)
        chord_gen = ChordGenerator(seed=seed, octave=4)
        chord_notes = chord_gen.generate(
            scale=scale, bars=bars, complexity=complexity * 0.5,
            progression="ii-v-i"
        )
        tracks.append(TrackData(name="Chords", channel=1, notes=chord_notes))

        # Improvised melody
        melody_gen = MelodyGenerator(seed=seed, octave=5)
        melody_notes = melody_gen.generate(scale=scale, bars=bars, complexity=complexity * 0.8)
        tracks.append(TrackData(name="Melody", channel=2, notes=melody_notes))

        return tracks
```

**Step 7: Update genres __init__.py to import all genres**

```python
"""Genre templates registry."""
from typing import Dict, List, Type
from producer.genres.base import Genre

_REGISTRY: Dict[str, Type[Genre]] = {}


def register(name: str):
    """Decorator to register a genre."""
    def decorator(cls: Type[Genre]):
        _REGISTRY[name] = cls
        return cls
    return decorator


def get_genre(name: str) -> Genre:
    """Get a genre instance by name."""
    if name not in _REGISTRY:
        raise ValueError(f"Unknown genre: {name}. Available: {list(_REGISTRY.keys())}")
    return _REGISTRY[name]()


def list_genres() -> List[str]:
    """List all available genre names."""
    return list(_REGISTRY.keys())


# Import genres to trigger registration
from producer.genres import lofi  # noqa: F401, E402
from producer.genres import house  # noqa: F401, E402
from producer.genres import synthwave  # noqa: F401, E402
from producer.genres import ambient  # noqa: F401, E402
from producer.genres import jazz  # noqa: F401, E402
```

**Step 8: Run tests to verify they pass**

Run: `pytest tests/test_all_genres.py -v`
Expected: All tests PASS

**Step 9: Run full test suite**

Run: `pytest -v`
Expected: All tests PASS

**Step 10: Commit**

```bash
git add producer/genres/*.py tests/test_all_genres.py
git commit -m "feat: add house, synthwave, ambient, and jazz genres"
```

---

## Task 13: Final Integration Test and Verification

**Files:**
- Create: `tests/test_integration.py`

**Step 1: Write integration test**

```python
"""Integration tests for full workflow."""
import os
import tempfile
import pytest
from producer import generate


class TestIntegration:
    def test_full_workflow_all_genres(self):
        """Generate a song with each genre and verify output."""
        genres = ["lo-fi", "house", "synthwave", "ambient", "jazz"]

        for genre in genres:
            with tempfile.NamedTemporaryFile(suffix=".mid", delete=False) as f:
                generate(
                    output=f.name,
                    genre=genre,
                    tempo=100,
                    key="Am",
                    duration=60,
                    complexity=0.5,
                    seed=12345
                )

                # Verify file exists and has content
                assert os.path.exists(f.name), f"File not created for {genre}"
                size = os.path.getsize(f.name)
                assert size > 100, f"File too small for {genre}: {size} bytes"

                os.unlink(f.name)

    def test_different_keys(self):
        """Test various key signatures."""
        keys = ["C", "Cm", "F#", "F#m", "Bb", "Bbm"]

        for key in keys:
            with tempfile.NamedTemporaryFile(suffix=".mid", delete=False) as f:
                generate(
                    output=f.name,
                    genre="lo-fi",
                    key=key,
                    duration=10,
                    seed=42
                )
                assert os.path.getsize(f.name) > 0
                os.unlink(f.name)

    def test_complexity_range(self):
        """Test full complexity range."""
        for complexity in [0.0, 0.25, 0.5, 0.75, 1.0]:
            with tempfile.NamedTemporaryFile(suffix=".mid", delete=False) as f:
                generate(
                    output=f.name,
                    genre="lo-fi",
                    complexity=complexity,
                    duration=10,
                    seed=42
                )
                assert os.path.getsize(f.name) > 0
                os.unlink(f.name)
```

**Step 2: Run integration tests**

Run: `pytest tests/test_integration.py -v`
Expected: All tests PASS

**Step 3: Run full test suite**

Run: `pytest -v --tb=short`
Expected: All tests PASS

**Step 4: Commit**

```bash
git add tests/test_integration.py
git commit -m "test: add integration tests"
```

**Step 5: Verify CLI works end-to-end**

Run: `python -m producer --genre lo-fi --tempo 85 --key Dm --duration 60 -o test_output.mid && ls -la test_output.mid && rm test_output.mid`
Expected: File created with non-zero size, then deleted

**Step 6: Final commit**

```bash
git log --oneline
```
Expected: See all commits in order

---

## Summary

This plan builds `producer` incrementally:

1. **Project setup** - Dependencies and structure
2. **Music theory** - Notes, scales, chords
3. **MIDI writer** - File output
4. **Track generators** - Drums, bass, chords, melody
5. **Genre system** - Templates defining style
6. **Arranger** - Song structure
7. **Generator** - Main orchestration
8. **CLI** - Command-line interface
9. **Additional genres** - House, synthwave, ambient, jazz
10. **Integration tests** - Full verification

Each task follows TDD, commits frequently, and builds on previous work.
