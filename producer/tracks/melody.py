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
