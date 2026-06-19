from tkinter import filedialog
from tkinter import *
import shutil
from pathlib import Path

from paths import CURRENT_VIDEOS_DIR


def ask_for_video_file():
    root = Tk()
    try:
        return filedialog.askopenfilename(
            initialdir="/",
            title="Select file",
            filetypes=(("mp4 files", "*.mp4"), ("all files", "*.*")),
        )
    finally:
        root.destroy()


def newclip(selected_file=None, target_dir=CURRENT_VIDEOS_DIR):
    if selected_file is None:
        selected_file = ask_for_video_file()
    if selected_file == "":
        print("No file selected")
        return None

    target_dir = Path(target_dir)
    target_dir.mkdir(exist_ok=True)
    destination = target_dir / Path(selected_file).name
    shutil.copy2(selected_file, destination)
    return str(destination)


if __name__ == "__main__":
    newclip()
