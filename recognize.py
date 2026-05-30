import cv2
import face_recognition
import pickle
import mysql.connector
import os
from datetime import datetime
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

cursor.execute("SELECT id, name, encoding FROM students")
known_ids, known_names, known_encodings = [], [], []

for student_id, name, encoding_blob in cursor.fetchall():
    known_ids.append(student_id)
    known_names.append(name)
    known_encodings.append(pickle.loads(encoding_blob))

print(f"✅ Loaded {len(known_encodings)} encodings.")

cap = cv2.VideoCapture(0)
frame_skip = 3
frame_counter = 0
attendance_display = {}

while True:
    ret, frame = cap.read()
    if not ret:
        continue

    frame_counter += 1
    if frame_counter % frame_skip != 0:
        continue

    small_frame = cv2.resize(frame, (0, 0), fx=0.5, fy=0.5)
    rgb = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
    face_locations = face_recognition.face_locations(rgb)
    face_encodings = face_recognition.face_encodings(rgb, face_locations)

    current_time = time.time()

    for encoding, face in zip(face_encodings, face_locations):
        matches = face_recognition.compare_faces(known_encodings, encoding, tolerance=0.5)
        if True in matches:
            idx = matches.index(True)
            student_id = known_ids[idx]
            name = known_names[idx]

            cursor.execute("SELECT * FROM attendance WHERE student_id=%s AND DATE(timestamp)=CURDATE()", (student_id,))
            if cursor.fetchone() is None:
                cursor.execute("INSERT INTO attendance (student_id) VALUES (%s)", (student_id,))
                conn.commit()
                attendance_display[student_id] = current_time
                print(f"✅ Attendance marked for {name} at {datetime.now().strftime('%H:%M:%S')}")

            # Draw face box
            top, right, bottom, left = [v * 2 for v in face]
            cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
            cv2.putText(frame, name, (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

    for student_id, timestamp in list(attendance_display.items()):
        if current_time - timestamp < 5:
            name = known_names[known_ids.index(student_id)]
            message = f"✅ Attendance marked for {name}"
            cv2.putText(frame, message, (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        else:
            del attendance_display[student_id]

    cv2.imshow("Smart Attendance", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
conn.close()
cv2.destroyAllWindows()
