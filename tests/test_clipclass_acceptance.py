# Test Plan
# - Partitions: plain clip rendering and clip rendering after an overlay is added.
# - Boundaries: one base clip plus one overlay is the minimum composite case.
# - Interface misuse/failure modes: MoviePy objects are faked to avoid external binaries and media.

import ClipClass


class FakeVideoFileClip:
    def __init__(self, filepath):
        self.filepath = filepath
        self.size = None
        self.duration = 10
        self.filename = filepath
        self.fadein_calls = []
        self.fadeout_calls = []

    def fadein(self, duration):
        faded = FakeVideoFileClip(self.filepath)
        faded.fadein_calls = self.fadein_calls + [duration]
        return faded

    def fadeout(self, duration):
        faded = FakeVideoFileClip(self.filepath)
        faded.fadeout_calls = self.fadeout_calls + [duration]
        return faded


class FakeTextClip:
    def __init__(self, input_text, color, bg_color, method, fontsize):
        self.input_text = input_text
        self.color = color
        self.bg_color = bg_color
        self.method = method
        self.fontsize = fontsize
        self.duration = None
        self.position = None

    def set_duration(self, duration):
        self.duration = duration
        return self

    def set_position(self, position):
        self.position = position
        return self


def test_render_returns_composite_when_clip_has_text_overlay(monkeypatch):
    # This protects overlay edits from being silently dropped during export.
    composite_calls = []

    def fake_composite_video_clip(clips):
        composite_calls.append(clips)
        return {"composite": clips}

    monkeypatch.setattr(ClipClass, "VideoFileClip", FakeVideoFileClip)
    monkeypatch.setattr(ClipClass, "TextClip", FakeTextClip)
    monkeypatch.setattr(ClipClass, "CompositeVideoClip", fake_composite_video_clip)

    clip = ClipClass.Clip("sample.mp4")
    clip.text_overlay("title", 100, 200)

    rendered = clip.render()

    assert rendered == {"composite": clip.composite_list}
    assert composite_calls == [clip.composite_list]


def test_render_returns_base_video_when_no_overlay_exists(monkeypatch):
    # This protects the simple export path from unnecessary compositing.
    monkeypatch.setattr(ClipClass, "VideoFileClip", FakeVideoFileClip)

    clip = ClipClass.Clip("sample.mp4")

    assert clip.render() is clip.video


def test_fade_effects_update_clip_and_base_composite_entry(monkeypatch):
    # This protects visual effects from diverging between preview state and export state.
    monkeypatch.setattr(ClipClass, "VideoFileClip", FakeVideoFileClip)

    clip = ClipClass.Clip("sample.mp4")
    clip.fadein()

    assert clip.video.fadein_calls == [0.5]
    assert clip.composite_list[0].fadein_calls == [0.5]

    clip.fadeout()

    assert clip.video.fadeout_calls == [0.5]
    assert clip.composite_list[0].fadeout_calls == [0.5]
