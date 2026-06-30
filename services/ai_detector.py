from ultralytics import YOLO

class AIDetector:

    def __init__(self):
        self.model = YOLO("yolov8n.pt")

    def detect_people(self, photo):
        results = self.model.predict(
            source=str(photo.file_path),
            classes=[0],
            conf=0.25,
            iou=0.45,
            verbose=False
        )

        people_count = 0

        for result in results:
            image_h, image_w = result.orig_shape
            image_area = image_w * image_h

            for box in result.boxes:
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                width = x2 - x1
                height = y2 - y1
                area = width * height

                if area < image_area * 0.002:
                    continue

                people_count += 1

        photo.people_count = people_count
        return people_count