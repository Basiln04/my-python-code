from collections import deque
import torch
from PIL import Image
from transformers import CLIPModel, CLIPProcessor


class Similarity:

    def __init__(self, model_name="openai/clip-vit-base-patch32", threshold=0.92, batch_size=32):

        self.threshold = threshold
        self.batch_size = batch_size

        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

        print("CLIPモデル読み込み中...")

        self.processor = CLIPProcessor.from_pretrained(model_name)
        self.model = CLIPModel.from_pretrained(model_name)

        self.model.to(self.device)
        self.model.eval()

        print(f"CLIP読込完了 ({self.device})")

    # -----------------------------------------------------
    # バッチサイズ自動調整
    # -----------------------------------------------------
    def _safe_forward(self, inputs):
        try:
            with torch.no_grad():
                return self.model.get_image_features(**inputs)
        except RuntimeError:
            # メモリ不足 → バッチサイズ半分にして再試行
            self.batch_size = max(1, self.batch_size // 2)
            print(f"バッチサイズ縮小 → {self.batch_size}")
            raise

    def _create_embeddings(self, photos):

        start = 0

        while start < len(photos):

            batch = photos[start:start + self.batch_size]

            images = [
                Image.open(photo.file_path).convert("RGB")
                for photo in batch
            ]

            inputs = self.processor(images=images, return_tensors="pt", padding=True)
            inputs = {k: v.to(self.device) for k, v in inputs.items()}

            try:
                features = self._safe_forward(inputs)
            except RuntimeError:
                continue  # バッチサイズ縮小後に再試行

            features = features / features.norm(dim=-1, keepdim=True)

            for photo, feature in zip(batch, features.cpu()):
                photo.embedding = feature

            start += self.batch_size

    # 以下は既存のまま
    def _create_similarity_matrix(self, photos):
        embeddings = torch.stack([photo.embedding for photo in photos])
        return torch.matmul(embeddings, embeddings.T)

    def _assign_scene_ids(self, photos, matrix):
        for photo in photos:
            photo.scene_id = -1
            photo.similarity = 0.0

        scene_id = 0

        for start in range(len(photos)):

            if photos[start].scene_id != -1:
                continue

            queue = deque([start])
            photos[start].scene_id = scene_id

            while queue:

                current = queue.popleft()

                for target in range(len(photos)):

                    if current == target:
                        continue

                    similarity = matrix[current][target].item()

                    if similarity < self.threshold:
                        continue

                    photos[current].similarity = max(photos[current].similarity, similarity)
                    photos[target].similarity = max(photos[target].similarity, similarity)

                    if photos[target].scene_id == -1:
                        photos[target].scene_id = scene_id
                        queue.append(target)

            scene_id += 1

        print(f"{scene_id}シーン検出")

    def analyze(self, photos):
        if len(photos) <= 1:
            for p in photos:
                p.scene_id = 0
                p.similarity = 1.0
            return

        self._create_embeddings(photos)
        matrix = self._create_similarity_matrix(photos)
        self._assign_scene_ids(photos, matrix)