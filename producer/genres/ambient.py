"""Ambient genre template."""
from typing import List, Optional
from producer.genres import register
from producer.genres.base import Genre
from producer.theory import Scale
from producer.midi_writer import TrackData
from producer.tracks import ChordGenerator, MelodyGenerator


@register("ambient")
class AmbientGenre(Genre):
    """Ambient: sparse, atmospheric pads and textures."""

    @property
    def name(self) -> str:
        return "ambient"

    @property
    def default_tempo(self) -> int:
        return 60

    @property
    def default_scale(self) -> str:
        return "major"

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

        # No drums for ambient

        # Long pad chords
        chord_gen = ChordGenerator(seed=seed, octave=3)
        chord_notes = chord_gen.generate(scale=scale, bars=bars, complexity=0.1)
        tracks.append(TrackData(name="Chords", channel=1, notes=chord_notes))

        # Sparse high melody
        melody_gen = MelodyGenerator(seed=seed, octave=5)
        melody_notes = melody_gen.generate(scale=scale, bars=bars, complexity=complexity * 0.3)
        tracks.append(TrackData(name="Melody", channel=2, notes=melody_notes))

        return tracks
