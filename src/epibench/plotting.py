"""Public Python API and shared implementation for EpiBenchmark plotting"""

from __future__ import annotations

from collections.abc import Iterable
from importlib import resources
import logging
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.figure import Figure
import polars as pl


from .build_plots import build_summary_figures, read_scores, validate_scores
from .load_library_challenge import load_library_challenge
from .path_utils import resolve_output_dir, resolve_path


logger = logging.getLogger(__name__)

PLOTS_FILENAME = "EpiBenchmark_plots.pdf"


def _load_score_file(score_file_path: str | Path) -> pl.DataFrame:
    """Resolve path and read a score CSV for a CLI plotting route."""
    resolved_score_file_path = resolve_path(score_file_path)
    if not resolved_score_file_path.exists():
        raise FileNotFoundError(f"Score file not found: {resolved_score_file_path}")
    if not resolved_score_file_path.is_file():
        raise ValueError(
            f"--score-file-path must be a file. Received: {resolved_score_file_path}"
        )

    logger.info("Loading scoring output...")
    return read_scores(resolved_score_file_path)


def _save_figures(
    figures: Iterable[Figure],
    output_dir: Path,
) -> Path:
    """Write figures to the preflighted standard PDF path."""
    output_pdf = output_dir / PLOTS_FILENAME
    logger.info("Writing PDF to %s", output_pdf)
    with PdfPages(output_pdf) as pdf:
        for figure in figures:
            pdf.savefig(figure, bbox_inches="tight")
            plt.close(figure)
    logger.info("Success ✅")
    logger.info("File executed successfully to end 🎉")
    logger.info("Output file at %s", output_pdf)
    return output_pdf


def plot(
    score_file: Any,
    output_path: str | Path | None = None,
) -> Path:
    """Load + validate scores, build summary figures, and save the PDF output.

    The destination defaults to the current working directory. Existing
    ``EpiBenchmark_plots.pdf`` files are never overwritten (FileExistsError fails and exits).
    """
    score_df = validate_scores(score_file)
    output_dir = resolve_output_dir(
        output_path or Path.cwd(),
        files_to_save=[PLOTS_FILENAME],
    )
    logger.info("Building figures...")
    figures = build_summary_figures(score_df)
    logger.info("Success ✅")
    return _save_figures(figures, output_dir)


def plot_challenge(
    challenge_name: str,
    score_file: Any,
    output_path: str | Path | None = None,
) -> Path:
    """Build and save challenge plots including the challenge comparison models.

    ``score_file`` must contain at least one non-baseline model. The baseline is
    taken from the challenge bundle when available, otherwise from ``score_file``.
    """
    logger.info("Loading challenge library...")
    challenge_definition = load_library_challenge(challenge_name)
    logger.info("Successfully loaded library challenge: %s ✅", challenge_name)

    users_scores = validate_scores(score_file)
    baseline_model = challenge_definition["baseline_model"]
    is_baseline = pl.col("model") == baseline_model
    submitted_scores = users_scores.filter(~is_baseline)
    if submitted_scores.is_empty():
        raise ValueError(
            "Please supply scores for at least one non-baseline model. "
            f"Baseline model {baseline_model} does not count towards model total."
        )

    output_dir = resolve_output_dir(
        output_path or Path.cwd(),
        files_to_save=[PLOTS_FILENAME],
    )

    scores_filename = challenge_definition["complete_model_scores_file"]
    scores_resource = resources.files("epibench").joinpath(
        "challenges-library", Path(challenge_name).stem, scores_filename
    )
    logger.info("Loading bundled complete-model scores from %s", scores_resource)
    with scores_resource.open("rb") as scores_file:
        complete_models_scores = validate_scores(pl.read_parquet(scores_file))

    submitted_scores = submitted_scores.with_columns(
        (pl.col("model") + "-USER-PROVIDED").alias("model")
    )
    score_frames = [complete_models_scores, submitted_scores]
    if complete_models_scores.filter(is_baseline).is_empty():
        score_frames.append(users_scores.filter(is_baseline))

    combined_scores = pl.concat(score_frames, how="vertical_relaxed")
    combined_scores = validate_scores(combined_scores)

    logger.info("Building figures...")
    figures = build_summary_figures(combined_scores)
    logger.info("Success ✅")
    return _save_figures(figures, output_dir)


def _plot_from_score_file(
    score_file_path: str | Path,
    output_path: str | Path | None = None,
) -> Path:
    """CLI adapter for plotting directly from a score CSV."""
    return plot(
        score_file=_load_score_file(score_file_path),
        output_path=output_path,
    )


def _plot_challenge_from_score_file(
    challenge_name: str,
    score_file_path: str | Path,
    output_path: str | Path | None = None,
) -> Path:
    """CLI adapter for challenge plotting from a score CSV."""
    return plot_challenge(
        challenge_name=challenge_name,
        score_file=_load_score_file(score_file_path),
        output_path=output_path,
    )
