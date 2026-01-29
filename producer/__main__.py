"""Command-line interface for producer."""
import argparse
import sys
from producer import generate
from producer.genres import list_genres


def main():
    parser = argparse.ArgumentParser(
        description="Generate algorithmic music as MIDI files."
    )
    parser.add_argument(
        "-o", "--output",
        default="output.mid",
        help="Output MIDI file path (default: output.mid)"
    )
    parser.add_argument(
        "--genre",
        default="lo-fi",
        choices=list_genres(),
        help="Music genre (default: lo-fi)"
    )
    parser.add_argument(
        "--tempo",
        type=int,
        default=None,
        help="Tempo in BPM (uses genre default if not specified)"
    )
    parser.add_argument(
        "--key",
        default="Cm",
        help="Key signature, e.g., Cm, F#, Bb (default: Cm)"
    )
    parser.add_argument(
        "--duration",
        type=int,
        default=120,
        help="Song duration in seconds (default: 120)"
    )
    parser.add_argument(
        "--complexity",
        type=float,
        default=0.5,
        help="Complexity 0.0-1.0 (default: 0.5)"
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Random seed for reproducibility"
    )

    args = parser.parse_args()

    try:
        generate(
            output=args.output,
            genre=args.genre,
            tempo=args.tempo,
            key=args.key,
            duration=args.duration,
            complexity=args.complexity,
            seed=args.seed,
        )
        print(f"Generated: {args.output}")
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
