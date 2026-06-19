from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CURRENT_VIDEOS_DIR = PROJECT_ROOT / "currentVideos"
FINAL_VIDEOS_DIR = PROJECT_ROOT / "finalVideos"


def ensure_media_directories():
    CURRENT_VIDEOS_DIR.mkdir(exist_ok=True)
    FINAL_VIDEOS_DIR.mkdir(exist_ok=True)


def current_video_path(filename):
    return CURRENT_VIDEOS_DIR / filename


def final_video_path(name):
    return FINAL_VIDEOS_DIR / f"{name}.mp4"
