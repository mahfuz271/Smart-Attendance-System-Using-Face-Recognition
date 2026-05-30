# Smart Attendance System Using Face Recognition

A university lab project (May 2025) submitted at **Green University of Bangladesh** under the supervision of **Sadia Afroze** (Assistant Professor). The system marks student attendance automatically using a webcam and face recognition — students are registered once with 5 face samples, then recognized live and logged into MySQL.

## Motivation

- Manual roll-call is slow and error-prone.
- Fingerprint scanners require physical contact.
- Goal: a fast, **contactless**, fully automatic attendance system.

## Features

- **Face registration** ([register.py](register.py)): captures 5 face samples from the webcam, averages the 128-d encodings, and stores the result alongside the student's name and roll number in MySQL.
- **Live recognition & attendance** ([recognize.py](recognize.py)): loads all known encodings, runs face detection on every 3rd webcam frame for speed, and matches faces with a `tolerance=0.5` threshold.
- **One-per-day logging**: a student is only inserted into `attendance` once per calendar day (checked with `DATE(timestamp)=CURDATE()`).
- **Visual feedback**: bounding box + name drawn over recognized faces, plus a 5-second on-screen "Attendance marked" confirmation.
- **Frame downscaling** to 50% before detection for real-time performance on a CPU.

## How it works

1. Webcam captures live video.
2. A face is detected in the frame (HOG-based detector from `face_recognition`).
3. The face is converted into a **128-dimensional embedding** by a FaceNet-style CNN (the dlib ResNet model bundled with `face_recognition`).
4. The embedding is compared against the encodings stored in MySQL using Euclidean distance (threshold `0.5`).
5. On a match, attendance is inserted once per calendar day.

## Tech stack

Python, OpenCV, `face_recognition` (dlib + FaceNet-style CNN), NumPy, MySQL (via `mysql-connector-python`).

## Setup

### 1. Prerequisites
- Python 3.8–3.11 (dlib wheels are easiest on these)
- A working webcam
- MySQL / MariaDB running locally
- On Windows: Visual C++ Build Tools and CMake are required to compile `dlib`

### 2. Install Python dependencies

```powershell
pip install -r requirements.txt
```

If `dlib` fails to build on Windows, install a prebuilt wheel matching your Python version before `pip install -r requirements.txt`.

### 3. Create the database

Run the schema in [schema.sql](schema.sql):

```powershell
mysql -u root -p < schema.sql
```

### 4. Configure DB credentials

Copy [.env.example](.env.example) to `.env` and fill in your MySQL credentials:

```powershell
copy .env.example .env
```

```
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=smart_attendance
```

`.env` is gitignored.

### 5. Run

```powershell
# Register a new student
python register.py

# Start live attendance
python recognize.py
```

Press `q` in the OpenCV window to quit.

## Project structure

```
.
├── register.py        # Capture face samples and store encoding in DB
├── recognize.py       # Live recognition + attendance logging
├── schema.sql         # MySQL table definitions
├── requirements.txt   # Python dependencies
├── .env.example       # Template for DB credentials
├── .gitignore
├── LICENSE
└── README.md
```

## Known limitations

- **No liveness detection** — a printed photo or phone screen can fool it.
- **Linear scan** of known encodings; fine for a class of ~50, not for thousands.
- One stored encoding per student (the mean of 5 samples) — varying lighting/angles may reduce accuracy.
- Biometric data (face encodings) is stored in MySQL; collect informed consent before registering anyone, and treat the database as sensitive.

## Future work

- **Liveness detection** to prevent photo/video spoofing.
- **Mobile face registration** so students can enroll without a desktop.
- **Emotion/mood detection** via a separate deep-learning head.

## License

MIT — see [LICENSE](LICENSE). Not intended for production deployment.
