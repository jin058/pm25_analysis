from pyhive import hive
import pymysql
import pandas as pd

# 连接配置（无需修改）
HIVE_CONFIG = {
    'host': 'localhost',
    'port': 10000,
    'username': 'hadoop',
    'database': 'pm25_analysis_db'
}

MYSQL_CONFIG = {
    'host': 'localhost',
    'user': 'hive',
    'password': 'ok',
    'database': 'pm25_db',
    'charset': 'utf8mb4',
    'use_unicode': True
}

# 表映射关系（Hive表MySQL表，字段一一对应）
TABLE_MAPPINGS = [
    {
        'hive_table': 'pm25_time_trend',
        'mysql_table': 'pm25_time_trend',
        'hive_columns': ['region', 'area_type', 'year_month', 'avg_pm25', 'max_pm25', 'min_pm25'],
        'mysql_columns': ['region', 'area_type', '`year_month`', 'avg_pm25', 'max_pm25', 'min_pm25']
    },
    {
        'hive_table': 'area_pm25_comparison',
        'mysql_table': 'area_pm25_comparison',
        'hive_columns': ['region', 'area_type', 'avg_pm25', 'avg_aqi', 'good_days_ratio', 'primary_pollutant'],
        'mysql_columns': ['region', 'area_type', 'avg_pm25', 'avg_aqi', 'good_days_ratio', 'primary_pollutant']
    },
    {
        'hive_table': 'pm25_meteor_corr',
        'mysql_table': 'pm25_meteor_corr',
        'hive_columns': ['region', 'meteor_factor', 'correlation_coeff', 'corr_description', 'data_count'],
        'mysql_columns': ['region', 'meteor_factor', 'correlation_coeff', 'corr_description', 'data_count']
    },
    {
        'hive_table': 'quality_level_by_season',
        'mysql_table': 'quality_level_by_season',
        'hive_columns': ['region', 'area_type', 'year', 'season', 'quality_level', 'day_count', 'percentage'],
        'mysql_columns': ['region', 'area_type', 'year', 'season', 'quality_level', 'day_count', 'percentage']
    },
    {
        'hive_table': 'station_pm25_ranking',
        'mysql_table': 'station_pm25_ranking',
        'hive_columns': ['region', 'area_type', 'station_name', 'avg_pm25', 'rank', 'year'],
        'mysql_columns': ['region', 'area_type', 'station_name', 'avg_pm25', '`rank`', 'year']
    }
]

def export_hive_to_mysql():
    # 连接Hive和MySQL
    hive_conn = None
    mysql_conn = None
    cursor = None
    try:
        # 连接Hive
        hive_conn = hive.Connection(**HIVE_CONFIG)
        print("Hive连接成功")
        
        # 连接MySQL
        mysql_conn = pymysql.connect(** MYSQL_CONFIG)
        cursor = mysql_conn.cursor()
        print("MySQL连接成功")

        # 循环导出每个表
        for mapping in TABLE_MAPPINGS:
            print(f"\n===== 开始导出 {mapping['hive_table']} =====")
            
            # 1. 从Hive读取数据
            hive_sql = f"SELECT {', '.join(mapping['hive_columns'])} FROM {mapping['hive_table']}"
            df = pd.read_sql(hive_sql, hive_conn)
            print(f"从Hive读取到 {len(df)} 条数据")
            
            # 2. 清空MySQL目标表
            cursor.execute(f"TRUNCATE TABLE {mapping['mysql_table']}")
            print(f"已清空MySQL表 {mapping['mysql_table']}")
            
            # 3. 批量插入MySQL
            placeholders = ', '.join(['%s'] * len(mapping['mysql_columns']))
            mysql_sql = f"INSERT INTO {mapping['mysql_table']} ({', '.join(mapping['mysql_columns'])}) VALUES ({placeholders})"
            data = [tuple(row) for row in df.values]
            cursor.executemany(mysql_sql, data)
            mysql_conn.commit()
            print(f"成功插入 {len(data)} 条数据到MySQL")

        print("\n===== 所有表导出完成！ =====")

    except Exception as e:
        print(f"\n导出失败：{str(e)}")
        if mysql_conn:
            mysql_conn.rollback()  # 出错回滚
    finally:
        # 关闭连接
        if hive_conn:
            hive_conn.close()
        if cursor:
            cursor.close()
        if mysql_conn:
            mysql_conn.close()
        print("连接已关闭")

if __name__ == "__main__":
    export_hive_to_mysql()
