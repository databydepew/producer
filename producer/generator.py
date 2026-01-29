"""Main song generator orchestration."""
from typing import Optional
from producer.theory import parse_key
from producer.genres import get_genre
from producer.arranger import Arranger
from producer.midi_writer import MidiWriter


def generate(
    output: str,
    genre: str = "lo-fi",
    tempo: Optional[int] = None,
    key: str = "Cm",
    duration: int = 120,
    complexity: float = 0.5,
    seed: Optional[int] = None,
) -> None:
    """Generate a song and write to MIDI file.

    Args:
        output: Output file path (.mid)
        genre: Genre name (e.g., 'lo-fi', 'house')
        tempo: BPM (uses genre default if not specified)
        key: Key signature (e.g., 'Cm', 'F#', 'Bb')
        duration: Song duration in seconds
        complexity: 0.0 (minimal) to 1.0 (busy)
        seed: Random seed for reproducibility
    """
    # Validate complexity
    complexity = max(0.0, min(1.0, complexity))

    # Get genre template
    genre_template = get_genre(genre)

    # Use genre default tempo if not specified
    actual_tempo = tempo or genre_template.default_tempo

    # Parse key
    root, quality = parse_key(key)

    # Calculate bars from duration
    # bars = (duration_seconds * tempo_bpm) / (beats_per_bar * seconds_per_minute)
    beats_per_bar = 4
    total_beats = (duration * actual_tempo) / 60
    total_bars = int(total_beats / beats_per_bar)
    total_bars = max(4, total_bars)  # Minimum 4 bars

    # Generate tracks from genre
    tracks = genre_template.generate_tracks(
        bars=total_bars,
        complexity=complexity,
        seed=seed,
        root=root,
        scale_quality=None,  # Use genre default
    )

    # Apply arrangement
    arranger = Arranger(total_bars=total_bars, seed=seed)
    arranged_tracks = arranger.apply_arrangement(tracks)

    # Write MIDI file
    writer = MidiWriter(tempo=actual_tempo)
    for track in arranged_tracks:
        writer.add_track(track)
    writer.write(output)
