from models.photo import Photo

SUPPORTED_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".bmp",
    ".tif", ".tiff", ".webp"
}

def load_photos(photo_folder):
    """
    指定フォルダ内の対応画像を Photo クラスとして読み込む。
    """

    photo_list = []

    files = sorted(
        [file for file in photo_folder.iterdir() if file.is_file()],
        key=lambda x: x.name
    )

    for file in files:

        if file.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue

        try:
            photo = Photo(file)
            photo_list.append(photo)

        except Exception as e:
            print(f"読み込み失敗: {file.name}")
            print(e)

    return photo_list