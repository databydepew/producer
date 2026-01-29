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
