"""Track generators for different instruments."""
from producer.tracks.drums import DrumGenerator
from producer.tracks.bass import BassGenerator
from producer.tracks.chords import ChordGenerator
from producer.tracks.melody import MelodyGenerator

__all__ = ["DrumGenerator", "BassGenerator", "ChordGenerator", "MelodyGenerator"]
