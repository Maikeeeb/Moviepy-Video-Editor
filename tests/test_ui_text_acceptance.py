# Test Plan
# - Partitions: short timeline labels and long timeline labels.
# - Boundaries: labels at the maximum length should stay unchanged; longer labels should shorten.
# - Interface misuse/failure modes: long filenames should not overflow or clip inside timeline buttons.

import ui_text


def test_short_timeline_label_keeps_filename():
    # This protects readable labels from being shortened unnecessarily.
    assert ui_text.timeline_label("clip.mp4", max_chars=12) == "clip.mp4"


def test_long_timeline_label_is_shortened_with_file_extension_visible():
    # This protects timeline buttons from clipping long filenames.
    label = ui_text.timeline_label("first_clip_with_long_name.mp4", max_chars=18)

    assert label.startswith("first_clip")
    assert label.endswith("...mp4")
    assert len(label) <= 18
