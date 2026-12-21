import os
import uuid
import cv2
from celery import shared_task
from django.conf import settings
from ultralytics import YOLO
from .models import UserProduct

# Singleton model cache (loaded once per worker process)
_MOBILE_MODEL = None
_DAMAGE_MODEL = None


def get_models():
    global _MOBILE_MODEL, _DAMAGE_MODEL
    if _MOBILE_MODEL is None:
        mobile_model_path = os.path.join(settings.BASE_DIR, "models", "last_mobiledetection.onnx")
        if not os.path.exists(mobile_model_path):
            mobile_model_path = os.path.join(settings.BASE_DIR, "models", "last_mobiledetection.pt")
        _MOBILE_MODEL = YOLO(mobile_model_path, task="detect")

    if _DAMAGE_MODEL is None:
        damage_model_path = os.path.join(settings.BASE_DIR, "models", "best.pt")
        _DAMAGE_MODEL = YOLO(damage_model_path)

    return _MOBILE_MODEL, _DAMAGE_MODEL


@shared_task(bind=True, max_retries=1)
def run_phone_detection_task(self, product_id):
    product = UserProduct.objects.get(id=product_id)
    img_path = product.original_image.path
    img = cv2.imread(img_path)

    mobile_model, damage_model = get_models()

    # Stage 1: Mobile Phone Detection
    mobile_results = mobile_model.predict(img_path, conf=0.25, save=False)
    phone_detected = (
        mobile_results[0].boxes is not None and len(mobile_results[0].boxes) > 0
    )

    if not phone_detected:
        product.detection_status = "unidentified"
        product.save(update_fields=["detection_status"])
        return {"status": "unidentified", "product_id": product_id}

    # Stage 2: Damage Detection
    damage_results = damage_model.predict(img_path, conf=0.01, imgsz=640, save=False)
    result = damage_results[0]

    DAMAGE_CLASSES = {"damage"}
    drawn_boxes = 0

    if result.boxes is not None:
        for box, cls_id, conf in zip(result.boxes.xyxy, result.boxes.cls, result.boxes.conf):
            class_name = damage_model.names[int(cls_id)].lower()
            confidence = float(conf)

            if class_name in DAMAGE_CLASSES and confidence > 0.01:
                drawn_boxes += 1
                x1, y1, x2, y2 = map(int, box)
                cv2.rectangle(img, (x1, y1), (x2, y2), (255, 0, 0), 2)
                cv2.putText(
                    img,
                    f"Damaged Region {confidence:.2f}",
                    (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (255, 0, 0),
                    2,
                )

    product.detection_status = "damaged" if drawn_boxes > 0 else "undamaged"

    output_dir = os.path.join(settings.MEDIA_ROOT, "user_products", "detected")
    os.makedirs(output_dir, exist_ok=True)
    output_name = f"detected_{uuid.uuid4().hex}.jpg"
    output_path = os.path.join(output_dir, output_name)

    cv2.imwrite(output_path, img)
    product.detected_image = f"user_products/detected/{output_name}"
    product.save(update_fields=["detection_status", "detected_image"])

    return {"status": product.detection_status, "product_id": product_id}
