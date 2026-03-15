"""
数据处理模块。

从原始轨迹中提取两个特征维度:
  - 时间跨度(小时): 最后一条记录时间 - 第一条记录时间
  - 基站数量: 轨迹中记录的条目数
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List

from .loader import Trajectory

TIME_FORMAT = "%Y-%m-%d %H:%M:%S"


@dataclass
class TrajectoryFeature:
    trajectory_id: str
    duration_hours: float  # 时间跨度(小时)
    station_count: int     # 基站数量


def _parse_time(time_str: str) -> datetime:
    return datetime.strptime(time_str, TIME_FORMAT)


def _compute_feature(tid: str, points: Trajectory) -> TrajectoryFeature | None:
    """从单条轨迹提取特征，数据不合法时返回 None。"""
    if len(points) < 1:
        return None
    try:
        t_start = _parse_time(points[0][0])
        t_end = _parse_time(points[-1][0])
    except (ValueError, IndexError):
        return None

    duration_hours = (t_end - t_start).total_seconds() / 3600
    return TrajectoryFeature(
        trajectory_id=tid,
        duration_hours=duration_hours,
        station_count=len(points),
    )


def extract_features(
    trajectories: Dict[str, Trajectory],
) -> List[TrajectoryFeature]:
    """
    批量提取轨迹特征。

    参数:
        trajectories: load_trajectories 返回的字典

    返回:
        特征列表(跳过不合法数据)
    """
    features: List[TrajectoryFeature] = []
    skipped = 0
    for tid, points in trajectories.items():
        feat = _compute_feature(tid, points)
        if feat is not None:
            features.append(feat)
        else:
            skipped += 1
    if skipped:
        print(f"[信息] 跳过 {skipped} 条不合法轨迹")
    return features
