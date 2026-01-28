# Producer: Algorithmic Music Generation Tool

## Overview

A Python tool that generates MIDI files from high-level parameters (genre, tempo, key, complexity). Output files can be imported into GarageBand for further editing and export.

## Core API

```python
from producer import generate

generate(
    output="my_song.mid",
    genre="lo-fi",        # lo-fi, house, synthwave, jazz, ambient
    tempo=85,             # BPM
    key="Cm",             # Key signature
    duration=120,         # Length in seconds
    complexity=0.5,       # 0.0 (minimal) to 1.0 (busy)
    seed=42               # Optional: reproducible generation
)
```

## Supported Genres

| Genre     | Characteristics                              |
|-----------|----------------------------------------------|
| lo-fi     | Chill beats, jazzy chords, simple melodies   |
| house     | Four-on-the-floor drums, driving basslines   |
| synthwave | Arpeggiated synths, retro drums              |
| ambient   | Sparse, atmospheric pads and textures        |
| jazz      | Swing rhythms, extended chords, walking bass |

## Architecture

```
Genre Template → Track Generators → Arranger → MIDI Writer
```

- **Genre Templates**: Define rules, patterns, instrument assignments, scale preferences
- **Track Generators**: Create drum, bass, chord, and melody patterns using weighted randomness and music theory
- **Arranger**: Structures song into sections (intro/verse/chorus/outro), controls which tracks play when
- **MIDI Writer**: Outputs standard multi-track .mid file

## Project Structure

```
producer/
├── __init__.py          # Exports generate() function
├── generator.py         # Main orchestration logic
├── arranger.py          # Song structure/sections
├── theory.py            # Scales, chords, progressions
├── midi_writer.py       # MIDI file output
├── genres/
│   ├── __init__.py      # Genre registry
│   ├── base.py          # Base genre template class
│   ├── lofi.py
│   ├── house.py
│   ├── synthwave.py
│   ├── ambient.py
│   └── jazz.py
└── tracks/
    ├── __init__.py
    ├── drums.py         # Drum pattern generator
    ├── bass.py          # Bassline generator
    ├── chords.py        # Chord/pad generator
    └── melody.py        # Melody generator
```

## Dependencies

- `midiutil` - MIDI file creation
- Python 3.9+

## Output Format

Multi-track MIDI file with:
- Track 1: Drums (Channel 10)
- Track 2: Bass (Channel 1)
- Track 3: Chords (Channel 2)
- Track 4: Melody (Channel 3)

GarageBand auto-assigns software instruments on import.
