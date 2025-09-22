from flask import Flask, request, jsonify
import mysql.connector
from datetime import datetime
from flask_cors import CORS   # 🔧 Tambahkan untuk Unity bisa akses API

app = Flask(__name__)
CORS(app)  # 🔧 aktifkan CORS

# 🔧 Konfigurasi Database
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',        # GANTI DENGAN USERNAME MySQL Anda
    'password': '',        # GANTI DENGAN PASSWORD MySQL Anda
    'database': 'scada_aws_data',
    'port': 3306
}

# 🔧 Helper: koneksi database
def get_db_connection():
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except mysql.connector.Error as err:
        print(f"❌ Error connecting to database: {err}")
        return None


# ✅ Endpoint: menerima data dari SCADA AWS (POST)
@app.route('/scada/aws-payload/', methods=['POST'])
def receive_aws_payload():
    if not request.is_json:
        return jsonify({"message": "Request harus JSON"}), 400

    payload = request.get_json()
    if "DataArray" not in payload or not isinstance(payload["DataArray"], list):
        return jsonify({"message": "Payload harus mengandung list 'DataArray'"}), 400

    data_array = payload["DataArray"]
    if not data_array:
        return jsonify({"message": "DataArray kosong"}), 200

    conn = get_db_connection()
    if conn is None:
        return jsonify({"message": "Koneksi database gagal"}), 500

    cursor = conn.cursor()
    insert_count, errors = 0, []

    for item in data_array:
        try:
            terminal_time_str = item.get('_terminalTime')
            group_tag = item.get('_groupTag')

            if not terminal_time_str or not group_tag:
                errors.append(f"Data wajib hilang: {item}")
                continue

            # Format waktu
            terminal_time_dt = datetime.strptime(terminal_time_str, '%Y-%m-%d %H:%M:%S.%f')

            sql = """
            INSERT INTO aws_readings (
                terminal_time, group_tag, par_sensor, solar_radiation,
                wind_speed, wind_direction, temperature, humidity, pressure, rainfall
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            values = (
                terminal_time_dt,
                group_tag,
                float(item.get('par_sensor')) if item.get('par_sensor') else None,
                float(item.get('solar_radiation')) if item.get('solar_radiation') else None,
                float(item.get('wind_speed')) if item.get('wind_speed') else None,
                float(item.get('wind_direction')) if item.get('wind_direction') else None,
                float(item.get('temperature')) if item.get('temperature') else None,
                float(item.get('humidity')) if item.get('humidity') else None,
                float(item.get('pressure')) if item.get('pressure') else None,
                float(item.get('rainfall')) if item.get('rainfall') else None,
            )
            cursor.execute(sql, values)
            insert_count += 1

        except Exception as e:
            errors.append(f"Kesalahan item {item}: {e}")

    try:
        conn.commit()
    except mysql.connector.Error as err:
        conn.rollback()
        return jsonify({"message": f"Commit gagal: {err}", "inserted": insert_count, "errors": errors}), 500
    finally:
        cursor.close()
        conn.close()

    return jsonify({
        "message": f"{insert_count} data berhasil disisipkan",
        "inserted": insert_count,
        "errors": errors
    }), (207 if errors else 200)


# ✅ Endpoint: ambil data terbaru (GET)
@app.route('/scada/aws-latest/', methods=['GET'])
def get_latest_aws_data():
    conn = get_db_connection()
    if conn is None:
        return jsonify({"message": "Koneksi database gagal"}), 500

    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT rainfall, par_sensor, solar_radiation, pressure,
                   humidity, wind_direction, wind_speed, temperature
            FROM aws_readings
            ORDER BY terminal_time DESC
            LIMIT 1
        """)
        row = cursor.fetchone()
        return jsonify(row if row else {})
    except Exception as e:
        return jsonify({"message": f"Kesalahan ambil data: {e}"}), 500
    finally:
        cursor.close()
        conn.close()


# ✅ Endpoint: ambil data trend (untuk grafik Unity)
@app.route('/scada/aws-trend/', methods=['GET'])
def get_trend_data():
    param = request.args.get('param', default='temperature', type=str)
    limit = request.args.get('limit', default=50, type=int)

    allowed = [
        "rainfall", "par_sensor", "solar_radiation", "pressure",
        "humidity", "wind_direction", "wind_speed", "temperature"
    ]
    if param not in allowed:
        return jsonify({"message": f"Parameter '{param}' tidak valid. Gunakan: {allowed}"}), 400

    conn = get_db_connection()
    if conn is None:
        return jsonify({"message": "Koneksi database gagal"}), 500

    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(f"""
            SELECT terminal_time, {param} as value
            FROM aws_readings
            WHERE {param} IS NOT NULL
            ORDER BY terminal_time DESC
            LIMIT %s
        """, (limit,))
        rows = cursor.fetchall()

        # Urut lama → baru, format sesuai kebutuhan Unity
        result = [
            {"timestamp": r["terminal_time"].strftime("%Y-%m-%d %H:%M:%S"), "value": float(r["value"])}
            for r in reversed(rows) if r["value"] is not None
        ]
        return jsonify(result)
    except Exception as e:
        return jsonify({"message": f"Kesalahan ambil trend: {e}"}), 500
    finally:
        cursor.close()
        conn.close()


# ✅ Run Flask
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)