# Test Plan
# - Partitions: output-name controls and timeline controls.
# - Boundaries: input bottom must stay above timeline button top with visible spacing.
# - Interface misuse/failure modes: fixed geometry should not regress into overlapping controls.

import ui_layout


def test_output_name_input_is_compact_and_does_not_overlap_timeline():
    # This protects the filename field from rendering as a large panel over the timeline.
    assert ui_layout.OUTPUT_NAME_INPUT_RECT[1][1] <= 50
    assert ui_layout.bottom(ui_layout.OUTPUT_NAME_INPUT_RECT) < ui_layout.TIMELINE_BUTTON_Y
