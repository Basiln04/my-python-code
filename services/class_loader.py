from services.photo_loader import load_photos


def extract_class_name(folder_name: str) -> str:
    """
    フォルダ名の「（」より前をクラス名として使用する。
    例： 'Camera01（2024）' → 'Camera01'
    """
    return (
        folder_name
        .split("(")[0]
        .split("（")[0]
        .strip()
    )


def load_classes(photo_root):
    """
    photosフォルダ配下のクラスフォルダを読み込み、
    {クラス名: Photoリスト} を返す。
    """

    class_photos = {}

    if not photo_root.exists():
        return class_photos

    folders = sorted(
        [folder for folder in photo_root.iterdir() if folder.is_dir()],
        key=lambda x: x.name
    )

    for folder in folders:

        class_name = extract_class_name(folder.name)

        if class_name in class_photos:
            raise ValueError(f"クラス名が重複しています: {class_name}")

        class_photos[class_name] = load_photos(folder)

    return class_photos