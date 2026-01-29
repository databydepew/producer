"""Base genre template class."""
from abc import ABC, abstractmethod
from typing import List, Optional
from producer.theory import Scale
from producer.midi_writer import TrackData


class Genre(ABC):
    """Base class for genre templates."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Genre name."""
        pass

    @property
    @abstractmethod
    def default_tempo(self) -> int:
        """Default tempo in BPM."""
        pass

    @property
    @abstractmethod
    def default_scale(self) -> str:
        """Default scale quality (e.g., 'minor', 'pentatonic_minor')."""
        pass

    @property
    def swing(self) -> float:
        """Swing amount 0.0-1.0."""
        return 0.0

    @abstractmethod
    def generate_tracks(
        self,
        bars: int,
        complexity: float,
        seed: Optional[int] = None,
        root: str = "C",
        scale_quality: Optional[str] = None,
    ) -> List[TrackData]:
        """Generate all tracks for this genre.

        Args:
            bars: Number of bars to generate
            complexity: 0.0 to 1.0
            seed: Random seed for reproducibility
            root: Root note (e.g., 'C', 'F#')
            scale_quality: Override default scale quality
        """
        pass
