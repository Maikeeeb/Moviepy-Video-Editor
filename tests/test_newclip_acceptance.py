# Test Plan
# - Partitions: selected file imports successfully; later tests cover canceled selection.
# - Boundaries: one tiny file verifies copy behavior without large media.
# - Interface misuse/failure modes: target directory may not exist and must be created.

from pathlib import Path

import newClip


def test_import_copies_selected_video_without_removing_source(tmp_path):
    # This protects user media from being removed from its original location during import.
    source = tmp_path / "source" / "clip.mp4"
    source.parent.mkdir()
    source.write_bytes(b"fake mp4")
    target_dir = tmp_path / "currentVideos"

    imported_path = newClip.newclip(selected_file=str(source), target_dir=target_dir)

    destination = target_dir / "clip.mp4"
    assert imported_path == str(destination)
    assert source.read_bytes() == b"fake mp4"
    assert destination.read_bytes() == b"fake mp4"


def test_import_cancel_returns_none_without_creating_target_dir(tmp_path):
    # This protects canceled file dialogs from producing empty placeholder files.
    target_dir = tmp_path / "currentVideos"

    imported_path = newClip.newclip(selected_file="", target_dir=target_dir)

    assert imported_path is None
    assert not target_dir.exists()


def test_import_uses_file_dialog_when_no_selected_file_is_provided(monkeypatch, tmp_path):
    # This protects the no-argument UI path while allowing tests to avoid a real dialog.
    source = tmp_path / "clip.mp4"
    source.write_bytes(b"fake mp4")
    target_dir = tmp_path / "currentVideos"

    monkeypatch.setattr(newClip, "ask_for_video_file", lambda: str(source))

    imported_path = newClip.newclip(target_dir=target_dir)

    assert imported_path == str(target_dir / "clip.mp4")
