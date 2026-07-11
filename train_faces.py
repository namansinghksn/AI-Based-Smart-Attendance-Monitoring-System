import face_recognition
import os
import pickle
import pandas as pd
import numpy as np

def train_model():
    dataset_path = "dataset"
    trained_path = "trained_faces"
    os.makedirs(trained_path, exist_ok=True)

    known_encodings = []
    known_names = []

    if not os.path.exists(dataset_path):
        print("❌ No dataset folder found. Capture some images first.")
        return

    folders = [d for d in os.listdir(dataset_path) if os.path.isdir(os.path.join(dataset_path, d))]
    if not folders:
        print("❌ No student folders found in dataset/. Capture images first.")
        return

    for student_folder in folders:
        student_path = os.path.join(dataset_path, student_folder)
        temp_encodings = []  # store all encodings for this person

        for img_file in os.listdir(student_path):
            if not img_file.lower().endswith(('.png', '.jpg', '.jpeg')):
                continue
            img_path = os.path.join(student_path, img_file)
            try:
                image = face_recognition.load_image_file(img_path)
                encs = face_recognition.face_encodings(image)
                if len(encs) == 0:
                    print(f"[WARN] No face found in {img_path} — skipping.")
                    continue
                temp_encodings.append(encs[0])
            except Exception as e:
                print(f"[ERR] Failed processing {img_path}: {e}")

        if len(temp_encodings) > 0:
            # ✅ Average encodings for stability
            avg_encoding = np.mean(temp_encodings, axis=0)
            known_encodings.append(avg_encoding)
            known_names.append(student_folder)
            print(f"[OK] Encoded {student_folder} ({len(temp_encodings)} images averaged).")
        else:
            print(f"[WARN] No valid encodings for {student_folder} — skipped.")

    if len(known_encodings) == 0:
        print("❌ No face encodings created. Ensure dataset images have clear faces.")
        return

    # ✅ Save encodings
    enc_path = os.path.join(trained_path, "encodings.pkl")
    with open(enc_path, "wb") as f:
        pickle.dump((known_encodings, known_names), f)
    print(f"✅ Training completed. Encodings saved: {len(known_encodings)} faces.")

    # ✅ Create or update students.xlsx
    students_data = []
    for combo in known_names:
        if "_" in combo:
            roll, name = combo.split("_", 1)
        else:
            roll, name = "", combo
        students_data.append({"Name": name, "Roll": roll})

    df_new = pd.DataFrame(students_data)
    students_file = "students.xlsx"

    if os.path.exists(students_file):
        try:
            df_old = pd.read_excel(students_file)
            df_combined = pd.concat([df_old, df_new], ignore_index=True)
            df_combined.drop_duplicates(subset=["Roll"], keep="last", inplace=True)
        except Exception as e:
            print(f"[WARN] Could not read existing students.xlsx: {e}")
            df_combined = df_new
    else:
        df_combined = df_new

    df_combined.to_excel(students_file, index=False)
    print(f"✅ Updated {students_file} with {len(df_combined)} students.")
    print("🎓 Training process finished successfully.")
