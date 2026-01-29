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
