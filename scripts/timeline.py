def import_selected_clip(clips, import_file, clip_factory):
    imported_path = import_file()
    if not imported_path:
        return None

    clip = clip_factory(imported_path)
    clips.append(clip)
    return clip


def reorder_clips(clips, current_index, target_index):
    clip = clips.pop(current_index)
    if target_index > current_index:
        target_index -= 1

    target_index = max(0, min(target_index, len(clips)))
    clips.insert(target_index, clip)
    return clips


def drop_target_index(remaining_button_centers, remaining_clip_indices, pointer_x, clip_count):
    for button_center, clip_index in zip(remaining_button_centers, remaining_clip_indices):
        if pointer_x <= button_center:
            return clip_index

    return clip_count
