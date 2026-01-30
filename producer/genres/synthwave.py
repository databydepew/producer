"""Synthwave genre template."""
from typing import List, Optional
from producer.genres import register
from producer.genres.base import Genre
from producer.theory import Scale
from producer.midi_writer import TrackData
from producer.tracks import DrumGenerator, BassGenerator, ChordGenerator, MelodyGenerator


@register("synthwave")
class SynthwaveGenre(Genre):
    """Synthwave: arpeggiated synths, retro drums."""

    @property
    def name(self) -> str:
        return "synthwave"

    @property
    def default_tempo(self) -> int:
        return 110

    @property
    def default_scale(self) -> str:
        return "minor"

    def generate_tracks(
        self,
        bars: int,
        complexity: float,
        seed: Optional[int] = None,
        root: str = "C",
        scale_quality: Optional[str] = None,
    ) -> List[TrackData]:
        tracks = []
        quality = scale_quality or self.default_scale
        scale = Scale(root, quality)

        # Retro drums
        drum_gen = DrumGenerator(seed=seed)
        drum_notes = drum_gen.generate(bars=bars, complexity=complexity * 0.6, swing=0.0)
        tracks.append(TrackData(name="Drums", channel=9, notes=drum_notes))

        # Synth bass
        bass_gen = BassGenerator(seed=seed, octave=2)
        bass_notes = bass_gen.generate(scale=scale, bars=bars, complexity=0.6)
        tracks.append(TrackData(name="Bass", channel=0, notes=bass_notes))

        # Arpeggiated chords (high complexity for arp effect)
        chord_gen = ChordGenerator(seed=seed, octave=4)
        chord_notes = chord_gen.generate(scale=scale, bars=bars, complexity=0.8)
        tracks.append(TrackData(name="Chords", channel=1, notes=chord_notes))

        # Lead melody
        melody_gen = MelodyGenerator(seed=seed, octave=5)
        melody_notes = melody_gen.generate(scale=scale, bars=bars, complexity=complexity * 0.7)
        tracks.append(TrackData(name="Melody", channel=2, notes=melody_notes))

        return tracks
