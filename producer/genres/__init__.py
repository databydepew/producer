"""Genre templates registry."""
from typing import Dict, List, Type
from producer.genres.base import Genre

_REGISTRY: Dict[str, Type[Genre]] = {}


def register(name: str):
    """Decorator to register a genre."""
    def decorator(cls: Type[Genre]):
        _REGISTRY[name] = cls
        return cls
    return decorator


def get_genre(name: str) -> Genre:
    """Get a genre instance by name."""
    if name not in _REGISTRY:
        raise ValueError(f"Unknown genre: {name}. Available: {list(_REGISTRY.keys())}")
    return _REGISTRY[name]()


def list_genres() -> List[str]:
    """List all available genre names."""
    return list(_REGISTRY.keys())


# Import genres to trigger registration
from producer.genres import lofi  # noqa: F401, E402
from producer.genres import house  # noqa: F401, E402
from producer.genres import synthwave  # noqa: F401, E402
from producer.genres import ambient  # noqa: F401, E402
from producer.genres import jazz  # noqa: F401, E402
