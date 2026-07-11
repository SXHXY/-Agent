import pandas as pd
import pymysql
import os

# ==========================
# 数据库连接信息
# ==========================
def get_db_conn():
    return pymysql.connect(
        host=os.getenv("MYSQL_HOST"),
        port=int(os.getenv("MYSQL_PORT")),
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("MYSQL_DATABASE"),
        charset="utf8mb4"
    )

# 每张表对应的主键字段
primary_key_map = {
    "user_info": "user_id",
    "goods_info": "goods_id",
    "promotion_info": "promotion_id",
    "order_info": "order_id",
    "traffic_log": "log_id"
}

# 清空表顺序：先子表，后主表
clear_table_order = [
    "order_info",
    "traffic_log",
    "user_info",
    "goods_info",
    "promotion_info"
]

# ==========================
# 第一步：自动清空全部数据表
# ==========================
print("===== 正在清空全部数据表 =====")
clear_conn = get_db_conn()
clear_cursor = clear_conn.cursor()
# 临时关闭外键约束，清空无阻碍
clear_cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")
for table in clear_table_order:
    clear_cursor.execute(f"TRUNCATE TABLE {table};")
    print(f"已清空 {table}")
clear_cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")
clear_conn.commit()
clear_cursor.close()
clear_conn.close()
print("===== 数据表清空完成，开始导入数据 =====")

# ==========================
# 需要导入的CSV
# ==========================
file_list = [
    ("user_info", "data/user_info.csv"),
    ("goods_info", "data/goods_info.csv"),
    ("promotion_info", "data/promotion_info.csv"),
    ("order_info", "data/order_info.csv"),
    ("traffic_log", "data/traffic_log.csv")
]

# 循环导入每张表
for table_name, file_path in file_list:
    print(f"\n========== 开始导入 {table_name} ==========")
    conn = get_db_conn()
    cursor = conn.cursor()
    closed_flag = False

    try:
        df = pd.read_csv(file_path, encoding="utf-8-sig")
        df = df.where(pd.notnull(df), None)

        # 校验CSV内部重复主键
        pk_col = primary_key_map[table_name]
        dup_df = df[df.duplicated(subset=[pk_col], keep=False)]
        if len(dup_df) > 0:
            print(f"\n【严重错误】{table_name}.csv 内部存在重复主键 {pk_col}！")
            print("重复行详情：")
            print(dup_df)
            conn.rollback()
            cursor.close()
            conn.close()
            closed_flag = True
            exit()

        # 拼接插入SQL，使用IGNORE自动跳过重复主键
        cols = ",".join(df.columns)
        place = ",".join(["%s"] * len(df.columns))
        # 核心改动：INSERT IGNORE
        insert_sql = f"INSERT IGNORE INTO {table_name} ({cols}) VALUES ({place})"
        batch_data = [tuple(row) for row in df.values]

        affected_rows = cursor.executemany(insert_sql, batch_data)
        conn.commit()
        # 计算跳过的重复行数
        skip_count = len(df) - affected_rows
        print(f"{table_name} 导入完成，成功写入 {affected_rows} 条，跳过重复冲突 {skip_count} 条")
        if skip_count > 0:
            print(f"警告：{table_name} 存在 {skip_count} 条主键冲突数据，已自动跳过")

    except Exception as err:
        conn.rollback()
        print(f"【导入失败】{table_name} 异常：{err}")
        cursor.close()
        conn.close()
        closed_flag = True
        exit()
    finally:
        # 只有未关闭时才执行关闭，消除Already closed报错
        if not closed_flag:
            cursor.close()
            conn.close()

print("\n===== 全部数据表导入完成 =====")