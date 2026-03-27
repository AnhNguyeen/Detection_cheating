from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import cv2
import numpy as np
from PIL import Image
import io
import base64
import joblib
from ultralytics import YOLO
import tensorflow as tf

app = FastAPI(title="Hệ Thống nhận diện hành vi gian lận")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

yolo_pose = YOLO('models/yolov8n-pose.pt')
dnn_model = tf.keras.models.load_model('models/dnn_pose_model_v2.h5')
le = joblib.load('models/label_encoder_v2.pkl')

def normalize_kpts(kpts):
    nose_point = kpts[0]
    if np.all(nose_point == 0):
        points_exist = kpts[np.any(kpts != 0, axis=1)]
        nose_point = points_exist[0] if len(points_exist) > 0 else np.array([0.5, 0.5])
    return (kpts - nose_point).flatten().tolist()

@app.post("/predict")
async def predict_cheating(file: UploadFile = File(...)):
    # Đọc ảnh gửi lên thành dạng bit
    image_bytes = await file.read()
    raw_image = Image.open(io.BytesIO(image_bytes))
    img_array = np.array(raw_image)

    if img_array.shape[2] == 4:
        img_array = cv2.cvtColor(img_array, cv2.COLOR_RGBA2RGB)
    img_bgr = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)

    annotated_img = img_bgr.copy()

    results = yolo_pose.predict(img_bgr, conf=0.5, iou=0.5, device='cpu', verbose=False)

    status_alert = "Normal"
    if len(results) > 0 and results[0].keypoints is not None:
        kpts = results[0].keypoints.xyn.cpu().numpy()
        boxes = results[0].boxes.xyxy.cpu().numpy()

        if len(kpts) > 0:
            for i in range(len(kpts)):
                person_kpts = kpts[i]
                box = boxes[i]

                num_zeros = np.sum(np.all(person_kpts == 0, axis=1))
                if num_zeros > 12:
                    continue

                norm_features = normalize_kpts(person_kpts)
                input_data = np.array(norm_features).reshape(1, 34)

                prediction_prob = dnn_model.predict(input_data, verbose=0)
                pred_class = (prediction_prob > 0.9).astype("int32")[0][0]
                label = le.inverse_transform([pred_class])[0]

                if label.lower() == 'abnormal':
                    status_alert = "Abnormal"

                x1, y1, x2, y2 = map(int, box)
                color = (0, 0, 255) if label.lower() == 'abnormal' else (0, 255, 0)
                cv2.rectangle(annotated_img, (x1, y1), (x2, y2), color, 3)
                cv2.putText(annotated_img, f"{label.upper()}", (x1, y1 - 15),
                            cv2.FONT_HERSHEY_SIMPLEX, 1.2, color, 3)

    _, buffer = cv2.imencode('.jpg', annotated_img)
    img_base64 = base64.b64encode(buffer).decode('utf-8')

    return {
        "status": "success",
        "global_alert": status_alert,
        "image_result": img_base64
    }
