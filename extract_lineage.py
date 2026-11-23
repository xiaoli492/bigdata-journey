import re
import os
import pymysql

# 配置
SPARK_SCRIPT_PATH = "day15_spark_job.py"  # 待解析的脚本名（放在当前目录）
DB_CONFIG = {
    "host": "127.0.0.1",
    "user": "root",
    "password": "Password123$",
    "database": "dqa",
    "charset": "utf8mb4"
}

def extract_lineage(script_path):
    """用正则从 PySpark 脚本提取 FROM 和 INSERT INTO"""
    lineages = []
    if not os.path.exists(script_path):
        print(f"[ERROR] 脚本 {script_path} 不存在！")
        return lineages

    with open(script_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 匹配 INSERT INTO [db.]table
    insert_matches = re.findall(r'INSERT\s+INTO\s+(?:(\w+)\.)?(\w+)', content, re.IGNORECASE)
    # 匹配 FROM [db.]table
    from_matches = re.findall(r'FROM\s+(?:(\w+)\.)?(\w+)', content, re.IGNORECASE)
    # 匹配 JOIN [db.]table
    join_matches = re.findall(r'JOIN\s+(?:(\w+)\.)?(\w+)', content, re.IGNORECASE)

    target_table = None
    if insert_matches:
        # 取最后一个 INSERT 作为最终目标表
        db, table = insert_matches[-1]
        target_table = f"{db}.{table}" if db else f"dqa.{table}"

    sources = set()
    for db, table in from_matches + join_matches:
        src = f"{db}.{table}" if db else f"dqa.{table}"
        sources.add(src)

    for src in sources:
        lineages.append((src, target_table, "INSERT/SELECT", os.path.basename(script_path)))

    return lineages

def save_to_mysql(lineages):
    """写入 MySQL meta_lineage 表"""
    conn = pymysql.connect(**DB_CONFIG)
    cursor = conn.cursor()
    sql = """INSERT INTO meta_lineage 
             (source_table, target_table, transform_type, script_name) 
             VALUES (%s, %s, %s, %s)
             ON DUPLICATE KEY UPDATE transform_type=VALUES(transform_type)"""
    cursor.executemany(sql, lineages)
    conn.commit()
    cursor.close()
    conn.close()
    print(f"[SUCCESS] 成功写入 {len(lineages)} 条血缘关系到 meta_lineage！")

if __name__ == "__main__":
    print("[INFO] 开始解析 PySpark 脚本...")
    lineage_data = extract_lineage(SPARK_SCRIPT_PATH)
    if lineage_data:
        print("[INFO] 解析到的血缘关系：", lineage_data)
        save_to_mysql(lineage_data)
    else:
        print("[WARNING] 未解析到血缘关系，请检查脚本内容！")
