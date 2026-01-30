"""House genre template."""
from typing import List, Optional
from producer.genres import register
from producer.genres.base import Genre
from producer.theory import Scale
from producer.midi_writer import TrackData
from producer.tracks import DrumGenerator, BassGenerator, ChordGenerator, MelodyGenerator


@register("house")
class HouseGenre(Genre):
    """House: four-on-the-floor drums, driving basslines."""

    @property
    def name(self) -> str:
        return "house"

    @property
    def default_tempo(self) -> int:
        return 124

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

        # Drums - four on the floor
        drum_gen = DrumGenerator(seed=seed)
        drum_notes = drum_gen.generate_pattern("four_on_floor", bars=bars)
        tracks.append(TrackData(name="Drums", channel=9, notes=drum_notes))

        # Driving bass
        bass_gen = BassGenerator(seed=seed, octave=2)
        bass_notes = bass_gen.generate(scale=scale, bars=bars, complexity=0.7)
        tracks.append(TrackData(name="Bass", channel=0, notes=bass_notes))

        # Stabs/chords
        chord_gen = ChordGenerator(seed=seed, octave=4)
        chord_notes = chord_gen.generate(scale=scale, bars=bars, complexity=complexity * 0.6)
        tracks.append(TrackData(name="Chords", channel=1, notes=chord_notes))

        # Simple melody/hook
        melody_gen = MelodyGenerator(seed=seed, octave=5)
        melody_notes = melody_gen.generate(scale=scale, bars=bars, complexity=complexity * 0.4)
        tracks.append(TrackData(name="Melody", channel=2, notes=melody_notes))

        return tracks
