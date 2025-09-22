from flask import Flask, request, jsonify
import mysql.connector
from datetime import datetime
from flask_cors import CORS # Tambahkan ini untuk Unity bisa mengakses API

app = Flask(__name__)
CORS(app) # Aktifkan CORS

# Konfigurasi Database - SESUAIKAN DENGAN PENGATURAN MYSQL ANDA
DB_CONFIG = {
    'host': 'localhost', # Gunakan localhost karena MySQL dan Flask ada di PC yang sama
    'user': 'root',      # GANTI DENGAN USERNAME MYSQL Anda
    'password': '',      # GANTI DENGAN PASSWORD MYSQL Anda
    'database': 'scada_aws_data',
    'port': 3306
}

# Helper: koneksi database
def get_db_connection():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except mysql.connector.Error as err:
        print(f"❌ Error connecting to database: {err}")
        return None

# Endpoint untuk menerima data dari SCADA
@app.route('/scada/aws-payload/', methods=['POST'])
def receive_aws_payload():
    if request.method == 'POST':
        data = request.json
        if not data:
            return jsonify({"error": "No data received"}), 400
        
        # Tambahkan timestamp ke data
        data['timestamp'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        # Simpan ke database
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            try:
                sql = """
                INSERT INTO realtime_aws_data (
                    humidity, par_sensor, pressure, rainfall, solar_radiation, 
                    temperature, wind_direction, wind_speed, timestamp
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """
                values = (
                    data.get('humidity'), data.get('par_sensor'), data.get('pressure'), 
                    data.get('rainfall'), data.get('solar_radiation'), 
                    data.get('temperature'), data.get('wind_direction'), 
                    data.get('wind_speed'), data.get('timestamp')
                )
                cursor.execute(sql, values)
                conn.commit()
                return jsonify({"message": "Data saved successfully", "data": data}), 200
            except mysql.connector.Error as err:
                conn.rollback()
                return jsonify({"error": f"Failed to save data: {err}"}), 500
            finally:
                cursor.close()
                conn.close()
        else:
            return jsonify({"error": "Database connection failed"}), 500
    
    return jsonify({"error": "Method not allowed"}), 405

# Endpoint untuk menyajikan data terbaru ke Unity
@app.route('/scada/aws-latest/', methods=['GET'])
def get_aws_latest():
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        try:
            sql = "SELECT * FROM realtime_aws_data ORDER BY timestamp DESC LIMIT 1"
            cursor.execute(sql)
            latest_data = cursor.fetchone()
            
            if latest_data:
                # Karena data dari MySQL adalah 'Decimal', konversi ke float
                for key in latest_data:
                    if isinstance(latest_data[key], float):
                        latest_data[key] = float(latest_data[key])

                return jsonify([latest_data]), 200 # Mengembalikan sebagai array, sesuai dengan skrip Unity
            else:
                return jsonify({"message": "No data found"}), 404
        except mysql.connector.Error as err:
            return jsonify({"error": f"Failed to fetch data: {err}"}), 500
        finally:
            cursor.close()
            conn.close()
    else: 
        return jsonify({"error": "Database connection failed"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
