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
