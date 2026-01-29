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
