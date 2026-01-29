"""Tests for genre templates."""
import pytest
from producer.genres import get_genre, list_genres
from producer.genres.base import Genre
from producer.genres.lofi import LofiGenre


class TestGenreRegistry:
    def test_list_genres(self):
        genres = list_genres()
        assert "lo-fi" in genres

    def test_get_genre(self):
        genre = get_genre("lo-fi")
        assert isinstance(genre, Genre)


class TestLofiGenre:
    def test_has_required_attributes(self):
        genre = LofiGenre()
        assert genre.name == "lo-fi"
        assert genre.default_tempo > 0
        assert genre.default_scale is not None

    def test_generate_tracks(self):
        genre = LofiGenre()
        tracks = genre.generate_tracks(
            bars=4,
            complexity=0.5,
            seed=42
        )
        assert len(tracks) > 0
        # Should have drums, bass, chords, melody
        track_names = [t.name.lower() for t in tracks]
        assert any("drum" in n for n in track_names)
        assert any("bass" in n for n in track_names)
