import json
from dataclasses import dataclass
from pathlib import Path

STATE_DIR = Path(__file__).resolve().parents[2]
STATE_FILE = STATE_DIR / ".queue_state.json"
TMP_FILE = STATE_DIR / ".queue_state.tmp"


@dataclass
class ConversionConfig:
    output_path: Path
    codec: str
    is_gpu: bool
    extra: dict


def save_queue_state(
        video_paths: list[Path], config: ConversionConfig) -> None:
    """Save the current queue state to a JSON file."""

    data = {
        'videos_list': [str(path) for path in video_paths],
        'output_path': str(config.output_path),
        'ffmpeg_settings': {
            'codec': config.codec,
            'gpu': config.is_gpu,
            'kwargs': config.extra
        }
    }

    with TMP_FILE.open("w", encoding="utf-8") as f:
        json.dump(data, f)

    TMP_FILE.replace(STATE_FILE)


def load_queue() -> tuple[list[Path], ConversionConfig] | None:
    try:
        with STATE_FILE.open("r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        return None

    videos_list = [Path(p) for p in data.get('videos_list', [])]
    output_path = data.get('output_path', None)
    ffmpeg_settings = data.get('ffmpeg_settings', None)

    if videos_list and output_path and ffmpeg_settings:
        return (
            videos_list, ConversionConfig(
                Path(output_path),
                ffmpeg_settings.get('codec') or 'libx264',
                ffmpeg_settings.get('gpu') or False,
                ffmpeg_settings.get('kwargs') or {}
            )
        )
    else:
        return None


def clear_queue() -> None:
    with STATE_FILE.open("r", encoding="utf-8") as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError:
            return
    video_list = data.get('videos_list', [])
    if len(video_list) == 0:
        STATE_FILE.unlink()
