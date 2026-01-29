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
