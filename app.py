from flask import Flask, request, jsonify, render_template, g
import sqlite3
from datetime import datetime

app = Flask(__name__)
DB = 'locations.db'

# --- DB helper ---
def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DB)
        db.row_factory = sqlite3.Row
    return db

def init_db():
    with app.app_context():
        db = get_db()
        db.execute('''
            CREATE TABLE IF NOT EXISTS locations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                latitude REAL,
                longitude REAL,
                accuracy REAL,
                client_timestamp TEXT,
                server_timestamp TEXT,
                ip TEXT,
                user_agent TEXT
            )
        ''')
        db.commit()

@app.teardown_appcontext
def close_db(error):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

# --- routes ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/save_location', methods=['POST'])
def save_location():
    data = request.get_json()
    if not data:
        return jsonify({'ok': False, 'error': 'No data received'}), 400

    lat = data.get('latitude')
    lon = data.get('longitude')
    accuracy = data.get('accuracy')
    client_ts = data.get('timestamp')
    ip = request.remote_addr
    ua = request.headers.get('User-Agent', '')
    server_ts = datetime.utcnow().isoformat() + 'Z'

    db = get_db()
    db.execute('''
        INSERT INTO locations (latitude, longitude, accuracy, client_timestamp, server_timestamp, ip, user_agent)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (lat, lon, accuracy, client_ts, server_ts, ip, ua))
    db.commit()

    return jsonify({'ok': True, 'server_timestamp': server_ts})

@app.route('/locations')
def show_locations():
    db = get_db()
    cur = db.execute('SELECT * FROM locations ORDER BY id DESC')
    locations = cur.fetchall()
    return render_template('locations.html', locations=locations)


if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5050, debug=True)
