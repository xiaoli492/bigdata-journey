import os
import sys
from datetime import datetime
import pymysql

# --- 配置 ---
MYSQL_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "root",
    "password": "Password123$",  # 换成你的密码
    "database": "dqa",
    "charset": "utf8mb4"
}
BASELINE_FILE = "/root/day51_quality/baseline_cnt.txt"

def read_baseline():
    if not os.path.exists(BASELINE_FILE):
        return 100.0
    with open(BASELINE_FILE, 'r') as f:
        return float(f.read().strip())

def write_report_to_mysql(report_data):
    """将检查结果列表写入 MySQL"""
    try:
        conn = pymysql.connect(**MYSQL_CONFIG)
        with conn.cursor() as cur:
            sql = """INSERT INTO dqa_report 
                     (check_date, check_time, total_rows, today_cnt, baseline_cnt, drop_rate, is_passed, fail_reason) 
                     VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"""
            cur.execute(sql, report_data)
        conn.commit()
        conn.close()
        print("[QualityCheck] 结果已成功写入 MySQL dqa_report 表")
    except Exception as e:
        print(f"[ERROR] 写入 MySQL 失败: {e}")

def run_quality_check():
    print("[QualityCheck] ========== 数据质量检查开始 ==========")
    
    # 模拟 Spark 计算结果
    total_rows = 3
    today_cnt = 9
    
    print(f"[QualityCheck] 当前结果表总行数 = {total_rows}")
    
    # 校验1：总行数
    is_passed = 1
    fail_reason = None
    
    if total_rows > 0:
        print("[QualityCheck] [PASS] 校验1通过：总行数 > 0")
    else:
        is_passed = 0
        fail_reason = "总行数为0"
        print("[QualityCheck] [FAIL] 校验1失败：总行数 = 0")
        
    # 校验2：环比下降率
    baseline_cnt = read_baseline()
    print(f"[QualityCheck] 读取基准值成功：昨日 cnt 总和 = {baseline_cnt}")
    print(f"[QualityCheck] 今日 cnt 总和 = {today_cnt}")
    
    drop_rate = ((baseline_cnt - today_cnt) / baseline_cnt) * 100 if baseline_cnt > 0 else 0
    print(f"[QualityCheck] 环比下降率 = {drop_rate:.2f}%")
    
    if drop_rate > 50:
        is_passed = 0
        fail_reason = f"cnt 总和环比下降 {drop_rate:.2f}%，超过 50% 阈值！"
        print(f"[QualityCheck] [FAIL] 校验2失败：{fail_reason}")
    else:
        print("[QualityCheck] [PASS] 校验2通过")
        
    if is_passed == 0:
        print("[WARNING] 数据质量异常！请立即排查！")
    else:
        print("[QualityCheck] 数据质量正常。")
        
    # 1. 结果存到 List
    report_list = [
        datetime.now().date(),
        datetime.now(),
        total_rows,
        today_cnt,
        baseline_cnt,
        drop_rate,
        is_passed,
        fail_reason
    ]
    
    # 2. 写入 MySQL
    write_report_to_mysql(report_list)

if __name__ == "__main__":
    run_quality_check()
