"""Tests for all genre implementations."""
import os
import tempfile
import pytest
from producer import generate
from producer.genres import list_genres, get_genre


class TestAllGenres:
    @pytest.mark.parametrize("genre_name", ["lo-fi", "house", "synthwave", "ambient", "jazz"])
    def test_genre_generates_valid_output(self, genre_name):
        with tempfile.NamedTemporaryFile(suffix=".mid", delete=False) as f:
            generate(
                output=f.name,
                genre=genre_name,
                duration=10,
                complexity=0.5,
                seed=42
            )
            assert os.path.exists(f.name)
            assert os.path.getsize(f.name) > 0
            os.unlink(f.name)

    def test_all_genres_registered(self):
        genres = list_genres()
        expected = ["lo-fi", "house", "synthwave", "ambient", "jazz"]
        for g in expected:
            assert g in genres
