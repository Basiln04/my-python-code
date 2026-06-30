import shutil
from pathlib import Path

def copy_photos(output_root: Path, month: str, class_name: str, photos):
    # 選択された出力フォルダを使う
    output_folder = output_root / month / class_name
    output_folder.mkdir(parents=True, exist_ok=True)

    # 既存ファイル削除
    for file in output_folder.iterdir():
        if file.is_file():
            file.unlink()

    # 写真コピー
    for photo in photos:
        shutil.copy2(photo.file_path, output_folder / photo.file_name)