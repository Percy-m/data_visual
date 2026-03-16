"""
output_manager.py
-----------------
管理输出路径：从环境变量读取根目录，创建各子目录，并提供统一接口。

子目录结构：
  <OUT_PUT_PATH>/
    histograms/     —— 每个特征的分布柱状图
    scatter/        —— 两两特征散点图 + PCA 散点图
    heatmaps/       —— 两两特征热力图 + PCA 热力图
"""

import os
from typing import Dict


OUTPUT_ENV_KEY = "OUT_PUT_PATH"

_SUBDIRS = ["histograms", "scatter", "heatmaps"]


def get_output_root() -> str:
    """
    从环境变量 OUT_PUT_PATH 读取输出根目录。

    Raises:
        EnvironmentError: 若环境变量未设置或为空
    """
    path = os.environ.get(OUTPUT_ENV_KEY, "").strip()
    if not path:
        raise EnvironmentError(
            f"环境变量 '{OUTPUT_ENV_KEY}' 未设置或为空，无法确定输出路径。"
        )
    return path


def setup_output_dirs(root: str) -> Dict[str, str]:
    """
    在 root 下创建所有子目录，返回 {子目录名: 绝对路径} 字典。

    Args:
        root: 输出根目录（由 get_output_root() 获取）

    Returns:
        例如 {"histograms": "/path/histograms", "scatter": "/path/scatter", ...}
    """
    dirs: Dict[str, str] = {}
    for name in _SUBDIRS:
        full_path = os.path.join(root, name)
        os.makedirs(full_path, exist_ok=True)
        dirs[name] = full_path
    return dirs
