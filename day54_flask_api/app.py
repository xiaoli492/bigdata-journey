from flask import Flask, jsonify
import pymysql
from pymysql.cursors import DictCursor

app = Flask(__name__)

# Doris 连接配置
DB_CONFIG = {
    'host': '127.0.0.1',
    'user': 'root',
    'password': 'Password123$',
    'database': 'test',
    'port': 9030,
    'charset': 'utf8mb4'
}

@app.route('/api/tag_counts', methods=['GET'])
def get_tag_counts():
    conn = None
    cursor = None
    try:
        # 连接 Doris
        conn = pymysql.connect(**DB_CONFIG, cursorclass=DictCursor)
        cursor = conn.cursor()
        
        # 查询数据
        cursor.execute("SELECT tag, cnt FROM tag_counts;")
        data = cursor.fetchall()
        
        return jsonify({'status': 200, 'data': data})
        
    except Exception as e:
        return jsonify({'status': 500, 'msg': str(e)}), 500
        
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

if __name__ == '__main__':
    # 监听 5000 端口
    app.run(host='0.0.0.0', port=5000, debug=False)
