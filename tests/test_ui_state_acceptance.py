# Test Plan
# - Partitions: empty timeline disables export; populated timeline enables export.
# - Boundaries: zero clips versus one clip is the critical state transition.
# - Interface misuse/failure modes: UI state should match backend export validation.

import ui_state


class FakeButton:
    def __init__(self):
        self.enabled = None

    def enable(self):
        self.enabled = True

    def disable(self):
        self.enabled = False


def test_export_button_is_disabled_for_empty_timeline():
    # This protects users from clicking export when the backend will reject the action.
    button = FakeButton()

    ui_state.sync_export_button_state(button, [])

    assert button.enabled is False


def test_export_button_is_enabled_when_timeline_has_clips():
    # This protects the valid export path from staying visually disabled after import.
    button = FakeButton()

    ui_state.sync_export_button_state(button, [object()])

    assert button.enabled is True
