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
