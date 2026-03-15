"""
大文件 JSON 流式加载模块。

针对百兆级 JSON 文件，使用 ijson 进行流式解析，避免一次性加载到内存。
如果文件较小或未安装 ijson，则回退到标准 json 模块。
"""

import json
from pathlib import Path
from typing import Dict, List, Tuple

# 单条轨迹: [(时间字符串, 基站id), ...]
Trajectory = List[Tuple[str, str]]


def _load_standard(path: Path) -> Dict[str, Trajectory]:
    """标准 json.load，适用于内存充足的场景。"""
    with open(path, "r", encoding="utf-8") as f:
        raw: Dict[str, list] = json.load(f)
    return {tid: [tuple(pt) for pt in points] for tid, points in raw.items()}


def _load_streaming(path: Path) -> Dict[str, Trajectory]:
    """使用 ijson 流式解析，内存占用极低。"""
    import ijson

    trajectories: Dict[str, Trajectory] = {}
    current_key: str | None = None
    current_list: Trajectory = []
    pair_buffer: list = []

    with open(path, "rb") as f:
        parser = ijson.parse(f)
        for prefix, event, value in parser:
            # 顶层 key
            if prefix == "" and event == "map_key":
                if current_key is not None:
                    trajectories[current_key] = current_list
                current_key = value
                current_list = []
                pair_buffer = []
            # 内层数组中的字符串值
            elif event == "string" and current_key is not None:
                pair_buffer.append(value)
                if len(pair_buffer) == 2:
                    current_list.append(tuple(pair_buffer))
                    pair_buffer = []

        # 最后一组
        if current_key is not None:
            trajectories[current_key] = current_list

    return trajectories


def load_trajectories(path: str | Path) -> Dict[str, Trajectory]:
    """
    加载轨迹 JSON 文件。

    参数:
        path: JSON 文件路径

    返回:
        {轨迹id: [(时间, 基站id), ...], ...}
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"文件不存在: {path}")

    file_size_mb = path.stat().st_size / (1024 * 1024)

    # 大于 50MB 尝试流式加载
    if file_size_mb > 50:
        try:
            return _load_streaming(path)
        except ImportError:
            print(f"[警告] 文件 {file_size_mb:.0f}MB，建议安装 ijson 以降低内存: pip install ijson")

    return _load_standard(path)
