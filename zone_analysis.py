import cv2
import numpy as np
from flask import Flask, render_template, Response, jsonify
from ultralytics import YOLO
import csv
from datetime import datetime
import os
import pandas as pd

app = Flask(__name__)

# Configurations
RTSP_URL = 'rtsp://admin:AiCRI2o24@192.168.6.250:554/cam/realmonitor?channel=1&subtype=00'
model = YOLO('best.pt')

ZONE_BOUNDARIES = {
    'Zone 1': {'x_min_ratio': 0.0, 'x_max_ratio': 0.5},
    'Zone 2': {'x_min_ratio': 0.5, 'x_max_ratio': 1.0}
}

ZONE_CSV_FILE = 'zone_counts_log.csv'

@app.route('/zone-dashboard')
def zone_dashboard():
    df = pd.read_csv('zone_counts_log.csv')
    data = df.to_dict(orient='records')
    return render_template('zone_dashboard.html', data=data)

def classify_zone(x_center, frame_width):
    for zone_name, bounds in ZONE_BOUNDARIES.items():
        x_min = bounds['x_min_ratio'] * frame_width
        x_max = bounds['x_max_ratio'] * frame_width
        if x_min <= x_center < x_max:
            return zone_name
    return 'Unknown'

def draw_zones(frame):
    height, width, _ = frame.shape
    mid_x = width // 2
    cv2.line(frame, (mid_x, 0), (mid_x, height), (255, 0, 0), 2)
    cv2.putText(frame, 'Zone 1', (int(mid_x/2) - 50, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255,0,0), 2)
    cv2.putText(frame, 'Zone 2', (mid_x + 50, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255,0,0), 2)
    return frame

def log_zone_counts_to_csv(zone_counts):
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    file_exists = os.path.isfile(ZONE_CSV_FILE)

    with open(ZONE_CSV_FILE, mode='a', newline='') as csv_file:
        fieldnames = ['timestamp'] + list(zone_counts.keys())
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)

        if not file_exists:
            writer.writeheader()

        row = {'timestamp': timestamp}
        row.update(zone_counts)
        writer.writerow(row)

    print(f"[LOG] Saved to CSV: {row}")

def process_frame(frame):
    height, width, _ = frame.shape
    results = model.predict(frame, conf=0.5)

    zone_counts = {'Zone 1': 0, 'Zone 2': 0}

    for result in results:
        for box in result.boxes:
            x1, y1, x2, y2 = box.xyxy[0]
            cx = (x1 + x2) / 2
            cy = (y1 + y2) / 2
            zone = classify_zone(cx.item(), width)

            if zone in zone_counts:
                zone_counts[zone] += 1

            cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
            cv2.putText(frame, f'{zone}', (int(x1), int(y1)-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,255,0), 2)

    frame = draw_zones(frame)

    # Log zone counts to CSV
    log_zone_counts_to_csv(zone_counts)

    y_offset = 50
    for zone, count in zone_counts.items():
        cv2.putText(frame, f'{zone} Count: {count}', (10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,0,255), 2)
        y_offset += 30

    return frame

@app.route('/')
def dashboard():
    return render_template('zone_dashboard.html')

@app.route('/heatmap-data')
def heatmap_data():
    try:
        df = pd.read_csv('zone_counts_log.csv')
        if df.empty:
            return jsonify({'Zone 1': 0, 'Zone 2': 0, 'timestamp': '--'})
        last = df.iloc[-1]
        return jsonify({
            'Zone 1': int(last['Zone 1']),
            'Zone 2': int(last['Zone 2']),
            'timestamp': last['timestamp']
        })
    except:
        return jsonify({'Zone 1': 0, 'Zone 2': 0, 'timestamp': '--'})

@app.route('/heatmap-dashboard')
def heatmap_dashboard():
    return render_template('heatmap_dashboard.html')

@app.route('/video_feed')
def video_feed():
    def generate():
        cap = cv2.VideoCapture(RTSP_URL)
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            frame = process_frame(frame)
            _, buffer = cv2.imencode('.jpg', frame)
            frame_bytes = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        cap.release()

    return Response(generate(), mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5025, debug=True)
