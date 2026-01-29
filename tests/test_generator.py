"""Tests for main generator."""
import os
import tempfile
import pytest
from producer import generate


class TestGenerate:
    def test_generate_creates_file(self):
        with tempfile.NamedTemporaryFile(suffix=".mid", delete=False) as f:
            generate(
                output=f.name,
                genre="lo-fi",
                tempo=85,
                key="Cm",
                duration=30,
                complexity=0.5,
                seed=42
            )
            assert os.path.exists(f.name)
            assert os.path.getsize(f.name) > 0
            os.unlink(f.name)

    def test_seed_reproducibility(self):
        with tempfile.NamedTemporaryFile(suffix=".mid", delete=False) as f1:
            with tempfile.NamedTemporaryFile(suffix=".mid", delete=False) as f2:
                generate(output=f1.name, genre="lo-fi", tempo=85,
                         key="Cm", duration=30, seed=42)
                generate(output=f2.name, genre="lo-fi", tempo=85,
                         key="Cm", duration=30, seed=42)

                # Files should be identical
                with open(f1.name, "rb") as a, open(f2.name, "rb") as b:
                    assert a.read() == b.read()

                os.unlink(f1.name)
                os.unlink(f2.name)

    def test_invalid_genre_raises(self):
        with pytest.raises(ValueError, match="Unknown genre"):
            generate(output="test.mid", genre="nonexistent")

    def test_complexity_bounds(self):
        # Should not raise
        with tempfile.NamedTemporaryFile(suffix=".mid", delete=False) as f:
            generate(output=f.name, genre="lo-fi", complexity=0.0, duration=10)
            os.unlink(f.name)
        with tempfile.NamedTemporaryFile(suffix=".mid", delete=False) as f:
            generate(output=f.name, genre="lo-fi", complexity=1.0, duration=10)
            os.unlink(f.name)
