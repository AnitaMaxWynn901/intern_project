from flask import Flask, request, jsonify
from ultralytics import YOLO
from datetime import datetime
import json
import os
import base64

app = Flask(__name__)

model = YOLO('best.pt')

SAVE_DIR = 'ai_box_images'
RESULTS_FILE = 'intrusion_results.json'
os.makedirs(SAVE_DIR, exist_ok=True)

def save_base64_image(base64_data, filename='ai_box_image.jpg'):
    img_data = base64.b64decode(base64_data)
    file_path = os.path.join(SAVE_DIR, filename)

    with open(file_path, 'wb') as f:
        f.write(img_data)

    print(f"Image saved to: {file_path}")
    return file_path

def run_detection(image_path):
    results = model.predict(image_path, conf=0.5)
    detections = []
    for result in results:
        for box in result.boxes:
            x1, y1, x2, y2 = box.xyxy[0]
            cx = (x1 + x2) / 2
            cy = (y1 + y2) / 2
            conf = box.conf[0].item()
            detections.append({
                'x_center': cx.item(),
                'y_center': cy.item(),
                'confidence': conf
            })
    return detections

def save_result(record):
    if os.path.exists(RESULTS_FILE):
        with open(RESULTS_FILE, 'r') as f:
            all_results = json.load(f)
    else:
        all_results = []

    all_results.append(record)

    with open(RESULTS_FILE, 'w') as f:
        json.dump(all_results, f, indent=4)

    print(f"Result saved to {RESULTS_FILE}")

@app.route('/ai-box/intrusion-detect', methods=['POST'])
def intrusion_detect():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Invalid or missing JSON data'}), 400

    print("=== Data Received from AI Box ===")
    print(json.dumps(data, indent=4))
    print("=== Received Data Keys ===")
    print(data.keys())

    image_base64 = data.get('imageUrl')

    # If no image, log and return
    if not image_base64:
        print("ERROR: 'image' key not found in data. Keys received:", data.keys())
        # Save the data to inspect manually
        with open('last_ai_box_payload.json', 'w') as f:
            json.dump(data, f, indent=4)
        return jsonify({'error': 'No image data in payload'}), 400

    timestamp_str = datetime.now().strftime('%Y%m%d_%H%M%S')
    image_filename = f'intrusion_{timestamp_str}.jpg'
    image_path = save_base64_image(image_base64, image_filename)

    detections = run_detection(image_path)
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    result_record = {
        'timestamp': timestamp,
        'equipmentName': data.get('equipmentName'),
        'taskName': data.get('taskName'),
        'image_path': image_path,
        'detection_count': len(detections),
        'detections': detections
    }

    save_result(result_record)

    return jsonify({'status': 'success', 'detection_count': len(detections)}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5025, debug=True)
