"""Lo-fi hip hop genre template."""
from typing import List, Optional
from producer.genres import register
from producer.genres.base import Genre
from producer.theory import Scale
from producer.midi_writer import TrackData
from producer.tracks import DrumGenerator, BassGenerator, ChordGenerator, MelodyGenerator


@register("lo-fi")
class LofiGenre(Genre):
    """Lo-fi hip hop: chill beats, jazzy chords, simple melodies."""

    @property
    def name(self) -> str:
        return "lo-fi"

    @property
    def default_tempo(self) -> int:
        return 75

    @property
    def default_scale(self) -> str:
        return "pentatonic_minor"

    @property
    def swing(self) -> float:
        return 0.3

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

        # Drums - channel 9 (10 in 1-indexed)
        drum_gen = DrumGenerator(seed=seed)
        drum_notes = drum_gen.generate(bars=bars, complexity=complexity * 0.7, swing=self.swing)
        tracks.append(TrackData(name="Drums", channel=9, notes=drum_notes))

        # Bass - channel 0
        bass_gen = BassGenerator(seed=seed, octave=2)
        bass_notes = bass_gen.generate(scale=scale, bars=bars, complexity=complexity * 0.6)
        tracks.append(TrackData(name="Bass", channel=0, notes=bass_notes))

        # Chords - channel 1
        chord_gen = ChordGenerator(seed=seed, octave=4)
        chord_notes = chord_gen.generate(scale=scale, bars=bars, complexity=complexity * 0.4)
        tracks.append(TrackData(name="Chords", channel=1, notes=chord_notes))

        # Melody - channel 2
        melody_gen = MelodyGenerator(seed=seed, octave=5)
        melody_notes = melody_gen.generate(scale=scale, bars=bars, complexity=complexity * 0.5)
        tracks.append(TrackData(name="Melody", channel=2, notes=melody_notes))

        return tracks
