# Test Plan
# - Partitions: canceled import; forward/backward reordering; edge-position drops.
# - Boundaries: existing one-item timeline verifies no accidental mutation; before first and
#   after last drop targets must be accepted.
# - Interface misuse/failure modes: importer can return None and clip creation must not run.

import timeline


def test_cancelled_import_leaves_timeline_unchanged():
    # This protects the UI import action from trying to create a Clip from None.
    existing_clip = object()
    clips = [existing_clip]

    def fail_if_called(filepath):
        raise AssertionError(f"clip factory should not be called for {filepath!r}")

    imported = timeline.import_selected_clip(clips, lambda: None, fail_if_called)

    assert imported is None
    assert clips == [existing_clip]


def test_successful_import_appends_created_clip_to_timeline():
    # This protects the UI import action from losing a valid selected file.
    clips = []

    imported = timeline.import_selected_clip(clips, lambda: "clip.mp4", lambda path: {"path": path})

    assert imported == {"path": "clip.mp4"}
    assert clips == [{"path": "clip.mp4"}]


def test_reorder_moves_clip_forward_before_target_index():
    # This protects drag/drop from using a boolean as an insertion index.
    clips = ["a", "b", "c", "d"]

    timeline.reorder_clips(clips, current_index=1, target_index=3)

    assert clips == ["a", "c", "b", "d"]


def test_reorder_moves_clip_backward_before_target_index():
    # This protects reverse-direction drag/drop from off-by-one insert behavior.
    clips = ["a", "b", "c", "d"]

    timeline.reorder_clips(clips, current_index=3, target_index=1)

    assert clips == ["a", "d", "b", "c"]


def test_drop_target_before_first_button_uses_start_of_timeline():
    # This protects drag/drop from getting stuck when the pointer is before every clip button.
    target_index = timeline.drop_target_index(
        remaining_button_centers=[250, 450],
        remaining_clip_indices=[1, 2],
        pointer_x=100,
        clip_count=3,
    )

    assert target_index == 1


def test_drop_target_after_last_button_uses_end_of_timeline():
    # This protects drag/drop from getting stuck when the pointer is after every clip button.
    target_index = timeline.drop_target_index(
        remaining_button_centers=[250, 450],
        remaining_clip_indices=[0, 1],
        pointer_x=700,
        clip_count=3,
    )

    assert target_index == 3
