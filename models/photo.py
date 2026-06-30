from pathlib import Path
from PIL import Image
from PIL.ExifTags import TAGS


class Photo:

    def __init__(self, file_path: Path):

        # -------------------------
        # 基本情報
        # -------------------------
        self.file_path = file_path
        self.file_name = file_path.name

        # 画像本体（OpenCVで読み込む）
        self.image = None

        # -------------------------
        # AI解析（YOLO）
        # -------------------------
        self.people_count = 0

        # -------------------------
        # 画質解析（OpenCV）
        # -------------------------
        self.blur_score = 0.0
        self.brightness = 0.0

        # -------------------------
        # 類似写真解析（CLIP）
        # -------------------------
        self.embedding = None
        self.scene_id = -1
        self.similarity = 0.0

        # -------------------------
        # 画像情報
        # -------------------------
        self.width = 0
        self.height = 0
        self.taken_date = None

        # -------------------------
        # スコアリング
        # -------------------------
        self.score = 0.0
        self.reasons = []

        # EXIF読み込み
        self.load_info()

    # -----------------------------------------------------
    # EXIF情報読み込み（画像サイズは analyzer が上書きする）
    # -----------------------------------------------------
    def load_info(self):

        try:
            with Image.open(self.file_path) as image:

                # EXIF取得
                exif = image.getexif()

                if exif:
                    for tag_id, value in exif.items():

                        tag = TAGS.get(tag_id, tag_id)

                        if tag == "DateTimeOriginal":
                            # 例： "2024:05:12 14:22:01"
                            self.taken_date = str(value)
                            break

        except Exception:
            # EXIFが壊れていても処理は続行
            self.taken_date = None

    # -----------------------------------------------------
    # デバッグ用
    # -----------------------------------------------------
    def __repr__(self):
        return f"Photo({self.file_name}, score={self.score})"