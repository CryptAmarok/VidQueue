from pathlib import Path

from ..utils import SUFFIX_FORMATS


def _get_videos(path_dir: Path) -> dict[str, Path]:
    return {
        p.stem: p for p in path_dir.iterdir()
        if p.is_file() and p.suffix.lower() in SUFFIX_FORMATS
    }


def get_matched_pairs(
    original_dir: Path,
    converted_dir: Path
) -> dict[str, tuple[Path, Path]]:
    """Pairs videos from two directories by matching stems."""
    orig_vids = _get_videos(original_dir)
    conv_vids = _get_videos(converted_dir)

    common_stems = orig_vids.keys() & conv_vids.keys()

    return {
        stem: (orig_vids[stem], conv_vids[stem])
        for stem in sorted(common_stems)
    }


def calculate_size_reduction(
    original_video_size: int,
    converted_video_size: int
) -> float:
    """Calculates the percentage reduction in file size."""

    if original_video_size == 0:
        return 0

    reduction = (1.0 - (converted_video_size/original_video_size)) * 100
    return round(reduction, 2)


def is_duration_mismatched(
    original_duration: float,
    converted_duration: float,
    tolerance: float = 0.5,
) -> bool:
    """Check if duration difference (in seconds) exceeds tolerance."""
    # Absolute Duration Difference
    delta_t = abs(original_duration - converted_duration)

    return delta_t > tolerance
