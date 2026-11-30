from importlib import import_module as _import_module
from typing import TYPE_CHECKING as _TYPE_CHECKING

__version__ = "0.0.1"
__author__ = "ACCIDDA"

if _TYPE_CHECKING:
    from .challenge import Challenge, Task
    from .creating import create
    from .fetching import fetch_challenge
    from .library import list_challenges
    from .plotting import plot, plot_challenge
    from .scoring import ScoreResult, score, score_challenge
    from .table_files import read_forecasts

_EXPORT_MODULES = {
    "Challenge": "challenge",
    "Task": "challenge",
    "create": "creating",
    "fetch_challenge": "fetching",
    "list_challenges": "library",
    "plot": "plotting",
    "plot_challenge": "plotting",
    "read_forecasts": "table_files",
    "ScoreResult": "scoring",
    "score": "scoring",
    "score_challenge": "scoring",
}


def __getattr__(name: str):
    """Load each public API entry point when it is first requested."""
    module_name = _EXPORT_MODULES.get(name)
    if module_name is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

    value = getattr(_import_module(f".{module_name}", __name__), name)
    globals()[name] = value
    return value


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))

__all__ = [
    "ScoreResult",
    "Challenge",
    "Task",
    "__author__",
    "__version__",
    "create",
    "fetch_challenge",
    "list_challenges",
    "plot",
    "plot_challenge",
    "read_forecasts",
    "score",
    "score_challenge",
]
