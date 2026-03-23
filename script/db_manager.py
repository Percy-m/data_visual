"""
db_manager.py
-------------
负责 visualization_results 表的读写操作。

依赖环境变量：
  JOB_ID        —— 作业唯一标识
  DB_HOST       —— 数据库主机（默认 localhost）
  DB_PORT       —— 数据库端口（默认 3306）
  DB_USER       —— 数据库用户名
  DB_PASSWORD   —— 数据库密码
  DB_NAME       —— 数据库名
"""

import json
import os
from typing import Any, Dict, Optional

import numpy as np
import pymysql
import pymysql.cursors

JOB_ID_ENV_KEY = "JOB_ID"


# --------------------------------------------------------------------------- #
#  连接 & 公共工具
# --------------------------------------------------------------------------- #

def get_job_id() -> str:
    """从环境变量获取 job_id，未设置时抛出异常。"""
    job_id = os.environ.get(JOB_ID_ENV_KEY, "").strip()
    if not job_id:
        raise EnvironmentError(
            f"环境变量 '{JOB_ID_ENV_KEY}' 未设置或为空。"
        )
    return job_id


def _get_connection() -> pymysql.connections.Connection:
    return pymysql.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        port=int(os.environ.get("DB_PORT", "3306")),
        user=os.environ.get("DB_USER"),
        password=os.environ.get("DB_PASSWORD"),
        database=os.environ.get("DB_NAME"),
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=False,
    )


# --------------------------------------------------------------------------- #
#  构建 JSON 数据
# --------------------------------------------------------------------------- #

def build_pca_statistics(
    explained_var: np.ndarray,
    is_actual_pca: bool,
) -> Dict[str, Any]:
    """
    将 compute_pca() 返回的 explained_variance_ratio 转为可入库的字典。

    Args:
        explained_var:  shape (n_components,) 的方差解释比，可能含 NaN
        is_actual_pca:  True 表示真正执行了 PCA，False 表示特征数不足补零
    """
    components = []
    for i, ratio in enumerate(explained_var):
        components.append({
            "index": i,
            "label": f"PC{i + 1}",
            "explained_variance_ratio": (
                None if np.isnan(ratio) else round(float(ratio), 6)
            ),
        })

    valid = [c["explained_variance_ratio"] for c in components
             if c["explained_variance_ratio"] is not None]

    return {
        "components": components,
        "total_explained_variance": round(sum(valid), 6) if valid else None,
        "is_actual_pca": is_actual_pca,
    }


# --------------------------------------------------------------------------- #
#  数据库写入
# --------------------------------------------------------------------------- #

def insert_visualization_result(
    job_id: str,
    output_dir: str,
    feature_count: int,
    sample_count: int,
    feature_statistics: Dict[str, Any],
) -> None:
    """
    写入一条可视化结果记录。
    pca_statistics 初始为 NULL，待 PCA 完成后由 update_pca_statistics 补充。
    """
    sql = """
        INSERT INTO visualization_results
            (job_id, output_dir, feature_count, sample_count, feature_statistics)
        VALUES (%s, %s, %s, %s, %s)
    """
    conn = _get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(sql, (
                job_id,
                output_dir,
                feature_count,
                sample_count,
                json.dumps(feature_statistics, ensure_ascii=False),
            ))
        conn.commit()
    finally:
        conn.close()


def update_pca_statistics(
    job_id: str,
    pca_statistics: Optional[Dict[str, Any]],
) -> None:
    """更新指定 job 的 pca_statistics 字段。"""
    sql = """
        UPDATE visualization_results
        SET pca_statistics = %s
        WHERE job_id = %s
    """
    conn = _get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(sql, (
                json.dumps(pca_statistics, ensure_ascii=False)
                if pca_statistics is not None else None,
                job_id,
            ))
        conn.commit()
    finally:
        conn.close()