def sync_export_button_state(export_button, clips):
    if clips:
        export_button.enable()
    else:
        export_button.disable()
