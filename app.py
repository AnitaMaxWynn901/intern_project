from flask import Flask, request, render_template
import mysql.connector
from datetime import datetime
import json

app = Flask(__name__)

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'internproject'
}

UNKNOWN_USER_ID = 4  # Set this to the correct ID of the 'Unknown' user

def get_userid_by_name(name):
    if not name or name.lower() == 'unknown':
        return UNKNOWN_USER_ID

    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE name = %s", (name,))
    result = cursor.fetchone()

    if result:
        userid = result[0]
    else:
        cursor.execute("INSERT INTO users (name) VALUES (%s)", (name,))
        conn.commit()
        userid = cursor.lastrowid

    cursor.close()
    conn.close()
    return userid

def convert_timestamp(ms_timestamp):
    dt = datetime.fromtimestamp(ms_timestamp / 1000)
    return dt.strftime('%Y-%m-%d %H:%M:%S')

@app.route('/face-detect', methods=['POST'])
def face_detect():
    data = request.get_json()
    if not data:
        return {'error': 'Invalid JSON'}, 400

    print("=== Data Received from AI Box ===")
    print(data)

    equipment_name = data.get('equipmentName')
    send_time = data.get('sendTime')
    location = None

    if equipment_name == 'B6':
        location = 'entrance'
    elif equipment_name == 'B6-Back':
        location = 'exit'

    if not location:
        return {'error': 'Unknown equipmentName'}, 400

    str_res = data.get('strRes')
    if str_res:
        parsed_res = json.loads(str_res)
        name = parsed_res.get('peopleName', 'Unknown')
        image_url = parsed_res.get('image')
    else:
        return {'error': 'Missing strRes data'}, 400

    timestamp = convert_timestamp(send_time) if send_time else datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    userid = get_userid_by_name(name)

    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()

    if location == 'entrance':
        cursor.execute("SELECT id FROM data WHERE userid = %s AND c1 IS NOT NULL AND c2 IS NULL ORDER BY c1 DESC LIMIT 1", (userid,))
        session = cursor.fetchone()
        if session:
            print(f"User {name} already checked in. Skipping entrance insert.")
        else:
            cursor.execute("INSERT INTO data (userid, c1, image) VALUES (%s, %s, %s)", (userid, timestamp, image_url))
            print(f"Inserted entrance time for {name} at {timestamp}.")

    elif location == 'exit':
        cursor.execute("SELECT id, c1 FROM data WHERE userid = %s AND c1 IS NOT NULL AND c2 IS NULL ORDER BY c1 DESC LIMIT 1", (userid,))
        latest_session = cursor.fetchone()
        if latest_session:
            data_id, time_in = latest_session
            time_in_dt = time_in if isinstance(time_in, datetime) else datetime.strptime(time_in, '%Y-%m-%d %H:%M:%S')
            time_out_dt = datetime.strptime(timestamp, '%Y-%m-%d %H:%M:%S')
            duration = str(time_out_dt - time_in_dt)
            cursor.execute("UPDATE data SET c2 = %s, duration = %s WHERE id = %s", (timestamp, duration, data_id))
            print(f"Updated exit time and duration for {name} at {timestamp}. Duration: {duration}")
        else:
            print(f"No previous session found. Skipping exit for {name}.")

    conn.commit()
    cursor.close()
    conn.close()

    return {'status': 'success', 'name': name, 'location': location, 'time': timestamp}

@app.route('/dashboard')
def dashboard():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT d.id, u.name, d.c1 AS time_in, d.c2 AS time_out, d.duration, d.image FROM data d JOIN users u ON d.userid = u.id ORDER BY d.id ASC")
    records = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('dashboard.html', records=records)

@app.route('/recalculate-durations')
def recalculate_durations():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()
    cursor.execute("SELECT id, c1, c2 FROM data WHERE c1 IS NOT NULL AND c2 IS NOT NULL")
    sessions = cursor.fetchall()

    for session in sessions:
        data_id, time_in, time_out = session
        time_in_dt = time_in if isinstance(time_in, datetime) else datetime.strptime(time_in, '%Y-%m-%d %H:%M:%S')
        time_out_dt = time_out if isinstance(time_out, datetime) else datetime.strptime(time_out, '%Y-%m-%d %H:%M:%S')
        duration = str(time_out_dt - time_in_dt)
        cursor.execute("UPDATE data SET duration = %s WHERE id = %s", (duration, data_id))
        print(f"Recalculated duration for record {data_id}: {duration}")

    conn.commit()
    cursor.close()
    conn.close()
    return {'status': 'completed', 'message': 'Durations recalculated for all records.'}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5050, debug=True)
