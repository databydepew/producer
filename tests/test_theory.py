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
