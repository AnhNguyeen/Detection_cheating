import streamlit as st
import cv2
import pandas as pd
import numpy as np
from PIL import Image
import joblib
import os

# Cấu hình trang
st.set_page_config(page_title="Hệ Thống Giám Sát AI - Deep Learning", layout="wide")
st.title("🛡️ Hệ Thống Phát Hiện Gian Lận Thi Cử (Phiên Bản V2 - Chuẩn Hóa)")
st.markdown("---")


# ==========================================
# HÀM MỚI: CHUẨN HÓA TỌA ĐỘ (NÂNG CẤP LỚN NHẤT)
# ==========================================
def normalize_kpts(kpts):
    nose_point = kpts[0]
    if np.all(nose_point == 0):
        points_exist = kpts[np.any(kpts != 0, axis=1)]
        nose_point = points_exist[0] if len(points_exist) > 0 else np.array([0.5, 0.5])
    return (kpts - nose_point).flatten().tolist()


# 1. Hàm tải mô hình tối ưu
@st.cache_resource
def load_models():
    # Load thư viện nặng bên trong để UI không bị treo
    from ultralytics import YOLO
    import tensorflow as tf

    # Tải YOLOv8-Pose
    yolo_model = YOLO('models/yolov8n-pose.pt')

    # NÂNG CẤP: Tải Mạng Nơ-ron Deep Learning V2 (.h5)
    dnn_model = tf.keras.models.load_model('models/dnn_pose_model_v2.h5')

    # NÂNG CẤP: Tải bộ dịch nhãn V2 (.pkl)
    label_encoder = joblib.load('models/label_encoder_v2.pkl')

    return yolo_model, dnn_model, label_encoder


# Hiển thị trạng thái load
with st.spinner('🚀 Đang khởi động bộ não AI V2...'):
    try:
        yolo_pose, dnn_model, le = load_models()
        st.sidebar.success("✅ AI V2 đã sẵn sàng hoạt động!")
    except Exception as e:
        st.error(
            f"❌ Lỗi tải mô hình: {e}. Trọng Anh nhớ kiểm tra lại xem đã copy 2 file V2 vào thư mục models/ chưa nhé!")

# 2. Giao diện tải ảnh
uploaded_file = st.file_uploader("Chọn ảnh phòng thi cần phân tích...", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    # Đọc ảnh
    raw_image = Image.open(uploaded_file)
    img_array = np.array(raw_image)

    # Chuyển đổi định dạng màu nếu cần
    if img_array.shape[2] == 4:
        img_array = cv2.cvtColor(img_array, cv2.COLOR_RGBA2RGB)

    if st.button("🔍 BẮT ĐẦU PHÂN TÍCH"):
        with st.spinner('Mắt thần AI đang quét khung xương và phân tích hành vi...'):
            # --- BƯỚC 1: YOLO VẼ KHUNG XƯƠNG ---
            results = yolo_pose.predict(img_array, conf=0.2, iou=0.5, device='cpu', verbose=False)

            # Lấy ảnh đã được vẽ khung xương sẵn từ YOLO
            annotated_img = results[0].plot()
            found_person = False

            # --- BƯỚC 2: TRÍCH XUẤT VÀ PHÂN TÍCH DNN ---
            if len(results) > 0 and results[0].keypoints is not None:
                kpts = results[0].keypoints.xyn.cpu().numpy()
                boxes = results[0].boxes.xyxy.cpu().numpy()

                if len(kpts) > 0:
                    found_person = True
                    for i in range(len(kpts)):
                        person_kpts = kpts[i]
                        box = boxes[i]

                        # NÂNG CẤP: Đồng bộ bộ lọc với lúc Train (Từ 8 lên 12 điểm)
                        # Tránh việc bỏ sót những dáng người đang cúi gập gầm bàn
                        num_zeros = np.sum(np.all(person_kpts == 0, axis=1))
                        if num_zeros > 12:
                            continue

                        # NÂNG CẤP: Áp dụng chuẩn hóa thay vì truyền thẳng tọa độ
                        norm_features = normalize_kpts(person_kpts)
                        input_data = np.array(norm_features).reshape(1, 34)

                        # Dự đoán bằng Deep Learning V2
                        prediction_prob = dnn_model.predict(input_data, verbose=0)

                        # Ngưỡng phân loại
                        pred_class = (prediction_prob > 0.5).astype("int32")[0][0]
                        label = le.inverse_transform([pred_class])[0]

                        # Vẽ nhãn lên ảnh
                        x1, y1, x2, y2 = map(int, box)
                        color = (0, 0, 255) if label.lower() == 'abnormal' else (0, 255, 0)

                        # Vẽ khung hình chữ nhật và chữ
                        cv2.rectangle(annotated_img, (x1, y1), (x2, y2), color, 3)
                        cv2.putText(annotated_img, f"{label.upper()}", (x1, y1 - 15),
                                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, color, 3)

            # --- BƯỚC 3: HIỂN THỊ KẾT QUẢ ---
            if not found_person:
                st.warning("⚠️ Không tìm thấy khung xương đủ tiêu chuẩn. Hãy thử ảnh rõ nét hơn!")
            else:
                final_img = cv2.cvtColor(annotated_img, cv2.COLOR_BGR2RGB)

                col1, col2 = st.columns(2)
                with col1:
                    st.image(raw_image, caption="Ảnh Gốc", use_container_width=True)
                with col2:
                    st.image(final_img, caption="Kết quả Phân tích Deep Learning V2", use_container_width=True)

                st.balloons()