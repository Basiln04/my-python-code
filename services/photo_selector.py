def select_photos(photo_list, count):

    if len(photo_list) <= count:
        return photo_list.copy()

    sorted_photos = sorted(photo_list, key=lambda p: p.score, reverse=True)

    selected = []
    selected_ids = set()
    used_scenes = set()

    for photo in sorted_photos:

        if photo.scene_id in used_scenes:
            continue

        selected.append(photo)
        selected_ids.add(id(photo))
        used_scenes.add(photo.scene_id)

        if len(selected) >= count:
            return selected

    for photo in sorted_photos:

        if id(photo) in selected_ids:
            continue

        selected.append(photo)
        selected_ids.add(id(photo))

        if len(selected) >= count:
            break

    return selected

from tkinter import filedialog

def select_folders():
    """写真フォルダと出力フォルダを選択する"""
    photo_folder = filedialog.askdirectory(title="写真フォルダを選択")
    output_folder = filedialog.askdirectory(title="出力フォルダを選択")
    return photo_folder, output_folder