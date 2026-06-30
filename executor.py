from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import cv2
import numpy as np
from ultralytics import YOLO
import torch
import clip
from PIL import Image
from photo import Photo


class Executor:

    def __init__(self, ui):

        self.ui = ui

        # YOLO（高速化：nanoモデル）
        self.yolo = YOLO("yolov8n.pt")

        # CLIP（精度維持：ViT-B/32）
        self.clip_model, self.clip_preprocess = clip.load("ViT-B/32", device="cpu")

        # CPUコア数に応じて並列化
        self.executor = ThreadPoolExecutor(max_workers=8)

    def load_image_fast(self, file_path: Path):
        try:
            img = cv2.imread(str(file_path))
            if img is None:
                return None

            # 画像を縮小（1280px以内）
            h, w = img.shape[:2]
            scale = 1280 / max(h, w)
            if scale < 1.0:
                img = cv2.resize(img, (int(w * scale), int(h * scale)))

            return img
        except Exception:
            return None

    def detect_people(self, img):
        try:
            results = self.yolo(img, verbose=False)
            count = 0
            for r in results:
                for box in r.boxes:
                    cls = int(box.cls[0])
                    if cls == 0:  # person
                        count += 1
            return count
        except Exception:
            return 0

    def compute_clip_embedding(self, img):
        try:
            rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            pil_img = Image.fromarray(rgb)
            tensor = self.clip_preprocess(pil_img).unsqueeze(0)
            with torch.no_grad():
                emb = self.clip_model.encode_image(tensor).cpu().numpy()[0]
            return emb
        except Exception:
            return None

    def analyze_quality(self, img):
        try:
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            blur = cv2.Laplacian(gray, cv2.CV_64F).var()
            brightness = np.mean(gray)
            return blur, brightness
        except Exception:
            return 0.0, 0.0

    def analyze_photo(self, file_path: Path):
        photo = Photo(file_path)
        img = self.load_image_fast(file_path)
        if img is None:
            return photo

        photo.people_count = self.detect_people(img)
        photo.embedding = self.compute_clip_embedding(img)
        photo.blur_score, photo.brightness = self.analyze_quality(img)

        score = 0
        score += min(photo.people_count * 10, 50)
        score += min(photo.blur_score / 10, 30)
        score += min(photo.brightness / 5, 20)
        photo.score = score

        return photo

    def run(self):
        photo_root = Path(self.ui.get_photo_folder())
        output_root = Path(self.ui.get_output_folder())
        selected_classes = self.ui.get_selected_classes()
        select_count = self.ui.get_select_count()

        self.ui.disable_start()
        self.ui.set_progress(0, "解析開始")

        all_photos = []

        for class_name in selected_classes:
            class_folder = photo_root / class_name
            files = sorted([f for f in class_folder.iterdir() if f.is_file()])

            futures = [self.executor.submit(self.analyze_photo, f) for f in files]
            results = []

            for i, future in enumerate(as_completed(futures)):
                photo = future.result()
                results.append(photo)
                progress = int((i + 1) / len(files) * 100)
                self.ui.set_progress(progress, f"{class_name} を解析中…")

            results.sort(key=lambda p: p.score, reverse=True)
            selected = results[:select_count]

            out_dir = output_root / class_name
            out_dir.mkdir(parents=True, exist_ok=True)

            for p in selected:
                dst = out_dir / p.file_name
                try:
                    with open(p.file_path, "rb") as src, open(dst, "wb") as dst_f:
                        dst_f.write(src.read())
                except:
                    pass

            all_photos.extend(selected)

        self.ui.set_progress(100, "完了")
        self.ui.enable_start()