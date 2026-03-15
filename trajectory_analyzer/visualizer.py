"""
可视化模块。

生成四张图:
  1. 时间跨度分布柱状图
  2. 基站数量分布柱状图
  3. 时间跨度 vs 基站数量 散点图
  4. 时间跨度 vs 基站数量 热力图
"""

from pathlib import Path
from typing import List

import matplotlib.pyplot as plt
import numpy as np

from .processor import TrajectoryFeature

# 支持中文显示
plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False


def _durations(features: List[TrajectoryFeature]) -> np.ndarray:
    return np.array([f.duration_hours for f in features])


def _counts(features: List[TrajectoryFeature]) -> np.ndarray:
    return np.array([f.station_count for f in features])


def plot_distribution(
    features: List[TrajectoryFeature],
    output_dir: str | Path = "output",
    bins: int = 50,
) -> List[Path]:
    """
    对时间跨度和基站数量分别生成分布柱状图。

    返回生成的文件路径列表。
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    saved: List[Path] = []

    durations = _durations(features)
    counts = _counts(features)

    # --- 时间跨度分布 ---
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.hist(durations, bins=bins, edgecolor="white", alpha=0.85)
    ax.set_xlabel("时间跨度 (小时)")
    ax.set_ylabel("轨迹数量")
    ax.set_title("轨迹时间跨度分布")
    path = output_dir / "duration_distribution.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    saved.append(path)

    # --- 基站数量分布 ---
    fig, ax = plt.subplots(figsize=(10, 6))
    max_count = int(counts.max()) if len(counts) else 1
    bin_edges = np.arange(0, max_count + 2) - 0.5 if max_count <= bins else bins
    ax.hist(counts, bins=bin_edges, edgecolor="white", alpha=0.85)
    ax.set_xlabel("基站数量")
    ax.set_ylabel("轨迹数量")
    ax.set_title("轨迹基站数量分布")
    path = output_dir / "station_count_distribution.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    saved.append(path)

    return saved


def plot_scatter(
    features: List[TrajectoryFeature],
    output_dir: str | Path = "output",
) -> Path:
    """
    生成时间跨度 vs 基站数量的二维散点图。

    返回生成的文件路径。
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    durations = _durations(features)
    counts = _counts(features)

    fig, ax = plt.subplots(figsize=(10, 8))
    ax.scatter(durations, counts, s=8, alpha=0.4, edgecolors="none")
    ax.set_xlabel("时间跨度 (小时)")
    ax.set_ylabel("基站数量")
    ax.set_title("时间跨度 vs 基站数量")
    path = output_dir / "duration_vs_station_scatter.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)

    return path


def plot_heatmap(
    features: List[TrajectoryFeature],
    output_dir: str | Path = "output",
    bins: int = 50,
    mode: str = "hist2d",
) -> Path:
    """
    生成时间跨度 vs 基站数量的二维热力图。

    参数:
        mode: "hist2d"(默认）或 "hexbin"

    返回生成的文件路径。
    """
    if mode not in ("hist2d", "hexbin"):
        raise ValueError(f"不支持的热力图模式: {mode!r}，可选 'hist2d' 或 'hexbin'")

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    durations = _durations(features)
    counts = _counts(features)

    fig, ax = plt.subplots(figsize=(10, 8))

    if mode == "hist2d":
        h = ax.hist2d(durations, counts, bins=bins, cmap="YlOrRd", cmin=1)
        fig.colorbar(h[3], ax=ax, label="轨迹数量")
    else:
        hb = ax.hexbin(durations, counts, gridsize=bins, cmap="YlOrRd", mincnt=1)
        fig.colorbar(hb, ax=ax, label="轨迹数量")

    ax.set_xlabel("时间跨度 (小时)")
    ax.set_ylabel("基站数量")
    ax.set_title(f"时间跨度 vs 基站数量 热力图 ({mode})")
    path = output_dir / f"duration_vs_station_heatmap_{mode}.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)

    return path
