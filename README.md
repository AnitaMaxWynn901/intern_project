
# Smart Retail Face Recognition System

This project is an AI-powered customer tracking system that uses face recognition to detect and log customer presence across multiple store zones. It records entry and exit times, calculates duration, and stores the data in a Supabase PostgreSQL database for real-time dashboard visualization.

---

## 📌 Features

- 🔍 Face detection and recognition using AI models
- 📷 Zone-based time tracking (entry, exit, shelf)
- ⏱️ Duration calculation per person per zone
- 🧠 Smart logging to Supabase (PostgreSQL)
- 🧾 Dashboard integration to visualize visits
- 🗃️ CSV-to-DB sync via Python + Supabase API

---

## 🏗️ System Architecture

1. **Camera** detects faces in real time
2. **AI Box / Python App** processes face recognition
3. **Supabase** stores `users` and `data` (visit logs)
4. **Flask Dashboard** displays historical data
5. Optionally tracks people across **multiple zones**

---

## 🗂️ Project Structure

```
intern_project/
├── app.py                  # Main Flask web app
├── detection.py            # YOLO / face recognition logic
├── db_connect.py           # PostgreSQL DB connector
├── zone_analysis.py        # Multi-zone detection logic
├── templates/
│   └── index.html          # Dashboard HTML template
├── static/
│   └── ...                 # CSS/JS/images
├── requirements.txt        # Python dependencies
├── internproject.sql       # SQL structure + sample data
└── README.md               # (this file)
```

---

## 🧪 How to Use

### ✅ 1. Clone the Project

```bash
git clone https://github.com/yourusername/intern_project.git
cd intern_project
```

### ✅ 2. Install Dependencies

```bash
pip install -r requirements.txt
```

> If using a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
```

### ✅ 3. Configure Supabase Connection

In `db_connect.py`, update with your Supabase credentials:

```python
conn = psycopg2.connect(
    host="your-host.supabase.co",
    port=5432,
    dbname="postgres",
    user="your_user",
    password="your_password"
)
```

### ✅ 4. Import Database Schema

Upload `internproject.sql` into your Supabase SQL Editor. It will create:

- `users` table (known customer names)
- `data` table (time logs with user ID, timestamps, image path)

### ✅ 5. Run the App

```bash
python app.py
```

Visit: [http://localhost:5000](http://localhost:5000)

---

## 🧾 Sample Data Schema

### `users` table

| id | name     |
|----|----------|
| 1  | Hae      |
| 2  | Linn     |

---

### `data` table

| id | userid | c1 (time in) | c2 (time out) | duration | image path |
|----|--------|--------------|---------------|----------|------------|

---

## 📊 Output Dashboard

- Shows who entered, at what time
- Duration stayed
- Zone summary (if enabled)
- Links to captured image files

---

## 🧠 Future Improvements

- Zone heatmaps
- Face embedding storage
- Real-time notifications (via Line/Discord)

---

## 👨‍💻 Author

**Sai Hae Naing Lay**  
Final-year Computer Engineering student  
Mae Fah Luang University, Thailand  
Intern Project: July 2025

---

## 📜 License

This project is for educational and demonstration purposes.
