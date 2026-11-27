from flask import Flask, jsonify
import pymysql

app = Flask(__name__)

# Doris 数据库连接配置
DORIS_CONFIG = {
    'host': '127.0.0.1',
    'port': 9030,
    'user': 'root',
    'password': '',
    'db': 'demo',
    'charset': 'utf8mb4'
}

@app.route('/')
def hello():
    return "Flask is connected to Doris!"

@app.route('/api/doris_click_count')
def doris_click_count():
    try:
        conn = pymysql.connect(**DORIS_CONFIG)
        cursor = conn.cursor()
        
        # 统计 event_type = 'click' 的数据量
        sql = "SELECT COUNT(*) AS cnt FROM user_log WHERE event_type = 'click'"
        cursor.execute(sql)
        result = cursor.fetchone()
        count = result[0] if result else 0
        
        cursor.close()
        conn.close()
        
        return jsonify({
            "status": "success",
            "click_count": count
        })
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
