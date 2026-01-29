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
