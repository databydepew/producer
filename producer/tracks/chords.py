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
