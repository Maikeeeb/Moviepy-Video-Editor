# Test Plan
# - Partitions: multiple clips export sequentially; later tests cover empty clip lists.
# - Boundaries: two clips verifies ordering without relying on a single-item special case.
# - Interface misuse/failure modes: MoviePy is faked so the test isolates editor behavior from
#   encoder availability and filesystem writes.

import pytest

import export


class RenderableClip:
    def __init__(self, rendered):
        self.rendered = rendered

    def render(self):
        return self.rendered


class FakeMovieClip:
    def __init__(self, name):
        self.name = name
        self.write_calls = []

    def write_videofile(self, *args, **kwargs):
        self.write_calls.append((args, kwargs))


def test_export_concatenates_rendered_clips_in_timeline_order(monkeypatch):
    # This protects the editor timeline contract: clips should play one after another.
    rendered_clips = [FakeMovieClip("first"), FakeMovieClip("second")]
    concatenate_calls = []

    def fake_composite_video_clip(clips):
        return FakeMovieClip("overlay:" + ",".join(clip.name for clip in clips))

    def fake_concatenate_videoclips(clips, padding):
        concatenate_calls.append((clips, padding))
        return FakeMovieClip("final")

    monkeypatch.setattr(export, "CompositeVideoClip", fake_composite_video_clip)
    monkeypatch.setattr(export, "concatenate_videoclips", fake_concatenate_videoclips)

    export.render(
        [RenderableClip(rendered_clips[0]), RenderableClip(rendered_clips[1])], "timeline"
    )

    assert concatenate_calls == [([rendered_clips[0], rendered_clips[1]], -1)]


def test_export_writes_to_project_final_videos_directory_when_cwd_changes(monkeypatch, tmp_path):
    # This protects exports from being written outside the project when launched elsewhere.
    rendered_clip = FakeMovieClip("clip")
    write_calls = []

    def fake_concatenate_videoclips(clips, padding):
        return rendered_clip

    def fake_write_videofile(*args, **kwargs):
        write_calls.append((args, kwargs))

    rendered_clip.write_videofile = fake_write_videofile
    monkeypatch.setattr(export, "concatenate_videoclips", fake_concatenate_videoclips)
    monkeypatch.chdir(tmp_path)

    export.render([RenderableClip(rendered_clip)], "timeline")

    expected_path = export.PROJECT_ROOT / "finalVideos" / "timeline.mp4"
    assert write_calls[0][0][0] == str(expected_path)


def test_export_rejects_empty_timeline_before_moviepy_rendering():
    # This protects users from an internal MoviePy IndexError when no clips are loaded.
    with pytest.raises(ValueError, match="Cannot export without clips"):
        export.render([], "empty")


def test_export_retries_without_codec_when_codec_write_fails(monkeypatch):
    # This protects the existing fallback path for machines where the requested codec fails.
    rendered_clip = FakeMovieClip("clip")
    write_calls = []

    class FailsFirstWriteClip:
        def write_videofile(self, *args, **kwargs):
            write_calls.append((args, kwargs))
            if len(write_calls) == 1:
                raise RuntimeError("codec unavailable")

    monkeypatch.setattr(
        export,
        "concatenate_videoclips",
        lambda clips, padding: FailsFirstWriteClip(),
    )

    export.render([RenderableClip(rendered_clip)], "fallback")

    assert len(write_calls) == 2
    assert write_calls[0][1]["codec"] == "h264"
    assert "codec" not in write_calls[1][1]
