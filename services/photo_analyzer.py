import cv2

class PhotoAnalyzer:

    def analyze(self, photo):
        image = cv2.imread(str(photo.file_path))

        if image is None:
            raise ValueError(f"画像を読み込めませんでした: {photo.file_path}")

        photo.image = image

        height, width = image.shape[:2]
        photo.width = width
        photo.height = height

        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        photo.blur_score = cv2.Laplacian(gray, cv2.CV_64F).var()
        photo.brightness = float(gray.mean())