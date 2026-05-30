import cv2
import face_recognition
import pickle
import mysql.connector
import numpy as np
import os
import time
from dotenv import load_dotenv

load_dotenv()

try:
    conn = mysql.connector.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        user=os.getenv('DB_USER', 'root'),
        password=os.getenv('DB_PASSWORD', ''),
        database=os.getenv('DB_NAME', 'smart_attendance')
    )
    cursor = conn.cursor()
except mysql.connector.Error as err:
    print("❌ DB connection failed:", err)
    exit()

name = input("Enter Student Name: ")
roll = input("Enter Roll Number: ")

cam = cv2.VideoCapture(0)
encodings = []
max_images = 5
print("\n📸 Please position your face in the camera frame.")
print("⚠️ Hold still while 5 samples are being collected.\n")

while len(encodings) < max_images:
    ret, frame = cam.read()
    if not ret:
        continue

    # Resize and convert to RGB
    small_frame = cv2.resize(frame, (0, 0), fx=0.5, fy=0.5)
    rgb = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

    # Detect face
    face_locations = face_recognition.face_locations(rgb)
    face_encs = face_recognition.face_encodings(rgb, face_locations)

    if face_encs:
        encodings.append(face_encs[0])
        print(f"✅ Face sample {len(encodings)}/{max_images} captured")
        time.sleep(1)

        for (top, right, bottom, left) in face_locations:
            cv2.rectangle(frame, (left*2, top*2), (right*2, bottom*2), (0, 255, 0), 2)
        cv2.putText(frame, f"{len(encodings)}/{max_images}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    else:
        cv2.putText(frame, "❌ No face detected", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

    cv2.imshow("Registration - Face Capture", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        print("🛑 Registration aborted.")
        break

cam.release()
cv2.destroyAllWindows()

if len(encodings) == max_images:
    avg_encoding = np.mean(encodings, axis=0)
    encoding_blob = pickle.dumps(avg_encoding)
    try:
        cursor.execute("INSERT INTO students (name, roll_no, encoding) VALUES (%s, %s, %s)",
                       (name, roll, encoding_blob))
        conn.commit()
        print("✅ Student registered successfully.")
    except mysql.connector.Error as err:
        print("❌ Error saving to database:", err)
else:
    print("⚠️ Incomplete capture. Face samples not saved.")

conn.close()
