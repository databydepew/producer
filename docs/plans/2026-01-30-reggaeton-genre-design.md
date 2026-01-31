# Reggaeton Genre Design

## Overview

Add reggaeton genre to the music generator with authentic dembow rhythm pattern and Latin urban music characteristics.

## Core Parameters

- **Tempo**: 95 BPM (modern reggaeton style)
- **Scale**: Natural minor (default)
- **Swing**: 0.15 (light humanization)

## Track Structure

### 1. Drums - Dembow Pattern

The signature reggaeton rhythm is the dembow pattern - a distinctive 2-bar (8-beat) repeating groove:

```
Beat:  1   &   2   &   3   &   4   &
Kick:  X       X       X   X
Snare:     X       X           X
```

**Implementation**: Enhance DrumGenerator to support rhythm patterns.

**Pattern Format**:
```python
{
    'kick': [0, 2, 3],      # Beat positions (0-3 for 1 bar)
    'snare': [0.5, 1.5, 3.5],  # Can use fractional beats
    'hihat': ...
}
```

**Complexity Behavior**:
- Low complexity: Strict pattern repetition
- Medium: Add occasional fills and variations
- High: More elaborate fills, additional percussion

### 2. Bass Track

Use existing BassGenerator with reggaeton-specific tuning:
- **Octave**: 2 (deep, heavy bass)
- **Complexity scaling**: `complexity * 0.7` (fairly active but not too busy)
- High syncopation to complement dembow kicks
- Bass hits on strong beats with syncopated fills

### 3. Chord Track

Mix of two styles based on measure/complexity:

**Stabs**: Short, percussive chord hits on beats 1 and 3 (or 1, 2.5, 3.5 for variation)
**Skanks**: Offbeat chords (on the "&" counts)

**Logic**:
- Low complexity: More stabs
- High complexity: More skanks and variation
- **Octave**: 4 (mid-range)
- **Complexity scaling**: `complexity * 0.5` (chords are supportive, not dominant)

### 4. Melody Track

Synth lead style using existing MelodyGenerator:
- **Octave**: 5 (clear, cutting through the mix)
- **Complexity scaling**: `complexity * 0.6` (moderate activity)
- Sustained notes, not overly busy
- Modern electronic synth feel

## Implementation Plan

### Files to Create

**`producer/genres/reggaeton.py`**
- ReggaetonGenre class implementing Genre interface
- Define dembow pattern constant
- Set up all four tracks with discussed parameters

### Files to Modify

**`producer/tracks/drums.py`** (DrumGenerator)
- Add `pattern` parameter to `generate()` method
- When pattern provided, use it as foundation and add variations based on complexity
- Keep existing algorithmic generation when no pattern specified

**`producer/genres/__init__.py`**
- Add import for reggaeton module to trigger registration

## Testing

Generate a test MIDI file with reggaeton genre to verify:
- Dembow rhythm sounds authentic
- All tracks work together
- Complexity parameter produces appropriate variation
