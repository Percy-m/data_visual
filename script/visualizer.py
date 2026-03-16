"""
visualizer.py
-------------
纯绘图模块：接受 numpy 数组，生成并保存图像，不感知文件路径策略。

提供三类图表：
  1. plot_histogram     —— 单特征分布柱状图
  2. plot_scatter       —— 两特征散点图
  3. plot_heatmap       —— 两特征二维密度热力图
  4. plot_pca_scatter   —— PCA 降维后散点图
  5. plot_pca_heatmap   —— PCA 降维后密度热力图
"""

from __future__ import annotations

import os
from typing import Optional

import numpy as np
import matplotlib
matplotlib.use("Agg")  # 无头环境，不弹出窗口
import matplotlib.pyplot as plt


# --------------------------------------------------------------------------- #
#  内部工具
# --------------------------------------------------------------------------- #

def _calc_bins(data: np.ndarray) -> int:
    """
    使用 Sturges 公式计算柱状图分段数，并限制在 [10, 50] 区间内，
    保证"段数适中"。
    """
    n = len(data)
    if n <= 1:
        return 10
    sturges = int(np.ceil(1 + 3.322 * np.log10(n)))
    return max(10, min(50, sturges))


def _scatter_alpha(n: int) -> float:
    """根据数据量自动调整散点透明度，避免过度重叠。"""
    return float(np.clip(5000 / max(n, 1), 0.005, 0.6))


def _save(fig: plt.Figure, path: str) -> str:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)
    return path


# --------------------------------------------------------------------------- #
#  公开接口
# --------------------------------------------------------------------------- #

def plot_histogram(data: np.ndarray, feature_name: str, output_dir: str) -> str:
    """
    绘制单一特征的分布柱状图。

    Args:
        data:         特征的标量数组
        feature_name: 特征名称（用于标题和文件名）
        output_dir:   输出目录

    Returns:
        保存的文件路径
    """
    bins = _calc_bins(data)

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.hist(data, bins=bins, edgecolor="white", linewidth=0.4,
            color="#4C72B0", alpha=0.85)
    ax.set_title(f"Distribution of '{feature_name}'", fontsize=13)
    ax.set_xlabel(feature_name, fontsize=11)
    ax.set_ylabel("Count", fontsize=11)
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    safe_name = feature_name.replace("/", "_").replace(" ", "_")
    path = os.path.join(output_dir, f"histogram_{safe_name}.png")
    return _save(fig, path)


def plot_scatter(
    x: np.ndarray,
    y: np.ndarray,
    x_name: str,
    y_name: str,
    output_dir: str,
    title_prefix: str = "",
) -> str:
    """
    绘制两特征的散点图。数据量较大时自动降低透明度。

    Returns:
        保存的文件路径
    """
    n = len(x)
    alpha = _scatter_alpha(n)

    fig, ax = plt.subplots(figsize=(8, 6))
    ax.scatter(x, y, s=2, alpha=alpha, color="#4C72B0", rasterized=True)

    title = f"{title_prefix}{x_name} vs {y_name}" if title_prefix else f"{x_name} vs {y_name}"
    ax.set_title(title, fontsize=13)
    ax.set_xlabel(x_name, fontsize=11)
    ax.set_ylabel(y_name, fontsize=11)
    ax.grid(linestyle="--", alpha=0.3)

    sx = x_name.replace("/", "_").replace(" ", "_")
    sy = y_name.replace("/", "_").replace(" ", "_")
    path = os.path.join(output_dir, f"scatter_{sx}_vs_{sy}.png")
    return _save(fig, path)


def plot_heatmap(
    x: np.ndarray,
    y: np.ndarray,
    x_name: str,
    y_name: str,
    output_dir: str,
    title_prefix: str = "",
) -> str:
    """
    绘制两特征的二维密度热力图（hist2d），适合大数据量展示密度分布。

    Returns:
        保存的文件路径
    """
    fig, ax = plt.subplots(figsize=(8, 6))
    h, _, _, img = ax.hist2d(x, y, bins=60, cmap="viridis")
    fig.colorbar(img, ax=ax, label="Count")

    title = f"{title_prefix}{x_name} vs {y_name}" if title_prefix else f"Heatmap: {x_name} vs {y_name}"
    ax.set_title(title, fontsize=13)
    ax.set_xlabel(x_name, fontsize=11)
    ax.set_ylabel(y_name, fontsize=11)

    sx = x_name.replace("/", "_").replace(" ", "_")
    sy = y_name.replace("/", "_").replace(" ", "_")
    path = os.path.join(output_dir, f"heatmap_{sx}_vs_{sy}.png")
    return _save(fig, path)


def plot_pca_scatter(
    X_reduced: np.ndarray,
    output_dir: str,
    explained_var: Optional[np.ndarray] = None,
) -> str:
    """
    绘制 PCA 降维后的散点图。

    Args:
        X_reduced:    shape (N, 2) 的降维矩阵
        output_dir:   输出目录
        explained_var: 各主成分解释方差比（可为 None 或含 NaN）

    Returns:
        保存的文件路径
    """
    n = len(X_reduced)
    alpha = _scatter_alpha(n)

    def _axis_label(idx: int) -> str:
        if explained_var is not None and not np.isnan(explained_var[idx]):
            return f"PC{idx + 1} ({explained_var[idx]:.1%})"
        return f"PC{idx + 1}"

    fig, ax = plt.subplots(figsize=(8, 6))
    ax.scatter(X_reduced[:, 0], X_reduced[:, 1],
               s=2, alpha=alpha, color="#DD8452", rasterized=True)
    ax.set_title("PCA — All Features (Scatter)", fontsize=13)
    ax.set_xlabel(_axis_label(0), fontsize=11)
    ax.set_ylabel(_axis_label(1), fontsize=11)
    ax.grid(linestyle="--", alpha=0.3)

    path = os.path.join(output_dir, "pca_all_features_scatter.png")
    return _save(fig, path)


def plot_pca_heatmap(
    X_reduced: np.ndarray,
    output_dir: str,
    explained_var: Optional[np.ndarray] = None,
) -> str:
    """
    绘制 PCA 降维后的二维密度热力图。

    Returns:
        保存的文件路径
    """
    def _axis_label(idx: int) -> str:
        if explained_var is not None and not np.isnan(explained_var[idx]):
            return f"PC{idx + 1} ({explained_var[idx]:.1%})"
        return f"PC{idx + 1}"

    fig, ax = plt.subplots(figsize=(8, 6))
    h, _, _, img = ax.hist2d(X_reduced[:, 0], X_reduced[:, 1],
                              bins=60, cmap="plasma")
    fig.colorbar(img, ax=ax, label="Count")
    ax.set_title("PCA — All Features (Heatmap)", fontsize=13)
    ax.set_xlabel(_axis_label(0), fontsize=11)
    ax.set_ylabel(_axis_label(1), fontsize=11)

    path = os.path.join(output_dir, "pca_all_features_heatmap.png")
    return _save(fig, path)
