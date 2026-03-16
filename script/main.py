"""
main.py
-------
插件入口：从环境变量读取输入/输出路径，协调各模块完成可视化生成。

流程：
  1. 读取环境变量 PLUGIN_INPUT_FILE_PATH / OUT_PUT_PATH
  2. 流式解析 JSON → 构建特征矩阵
  3. 生成每个特征的分布柱状图
  4. 生成任意两两特征的散点图 + 热力图
  5. 若特征数 >= 2，对全量特征执行 PCA，生成散点图 + 热力图
"""

import os
import sys
from itertools import combinations

from data_loader import stream_feature_records
from data_processor import build_feature_matrix, compute_pca
from output_manager import get_output_root, setup_output_dirs
from visualizer import (
    plot_histogram,
    plot_scatter,
    plot_heatmap,
    plot_pca_scatter,
    plot_pca_heatmap,
)

INPUT_ENV_KEY = "PLUGIN_INPUT_FILE_PATH"


def _get_input_path() -> str:
    path = os.environ.get(INPUT_ENV_KEY, "").strip()
    if not path:
        raise EnvironmentError(
            f"环境变量 '{INPUT_ENV_KEY}' 未设置或为空，无法确定输入文件路径。"
        )
    if not os.path.isfile(path):
        raise FileNotFoundError(f"输入文件不存在：{path}")
    return path


def main() -> None:
    # ------------------------------------------------------------------ #
    #  1. 路径解析
    # ------------------------------------------------------------------ #
    input_path = _get_input_path()
    output_root = get_output_root()
    dirs = setup_output_dirs(output_root)

    print(f"[info] 输入文件：{input_path}")
    print(f"[info] 输出目录：{output_root}")

    # ------------------------------------------------------------------ #
    #  2. 流式加载 + 特征矩阵构建
    # ------------------------------------------------------------------ #
    print("[info] 正在解析 JSON 文件（流式读取）...")
    records = stream_feature_records(input_path)
    feature_matrix = build_feature_matrix(records)

    if not feature_matrix:
        print("[warn] 未解析到任何特征数据，退出。", file=sys.stderr)
        sys.exit(1)

    feature_names = list(feature_matrix.keys())
    n_features = len(feature_names)
    n_samples = len(next(iter(feature_matrix.values())))
    print(f"[info] 特征数量：{n_features}，样本数量：{n_samples:,}")
    print(f"[info] 特征列表：{feature_names}")

    # ------------------------------------------------------------------ #
    #  3. 每个特征的分布柱状图
    # ------------------------------------------------------------------ #
    print("[info] 生成分布柱状图...")
    for name in feature_names:
        path = plot_histogram(feature_matrix[name], name, dirs["histograms"])
        print(f"  -> {path}")

    # ------------------------------------------------------------------ #
    #  4. 两两特征散点图 + 热力图
    # ------------------------------------------------------------------ #
    if n_features >= 2:
        print("[info] 生成两两特征散点图 & 热力图...")
        for name_a, name_b in combinations(feature_names, 2):
            x = feature_matrix[name_a]
            y = feature_matrix[name_b]
            p1 = plot_scatter(x, y, name_a, name_b, dirs["scatter"])
            p2 = plot_heatmap(x, y, name_a, name_b, dirs["heatmaps"])
            print(f"  -> {p1}")
            print(f"  -> {p2}")

    # ------------------------------------------------------------------ #
    #  5. 全量特征 PCA 可视化（特征数 >= 2 时执行）
    # ------------------------------------------------------------------ #
    if n_features >= 2:
        print("[info] 执行 PCA 降维并生成全量特征可视化...")
        X_reduced, explained_var, _ = compute_pca(feature_matrix, n_components=2)
        p3 = plot_pca_scatter(X_reduced, dirs["scatter"], explained_var)
        p4 = plot_pca_heatmap(X_reduced, dirs["heatmaps"], explained_var)
        print(f"  -> {p3}")
        print(f"  -> {p4}")

    print(f"[done] 所有图表已保存至：{output_root}")


if __name__ == "__main__":
    main()
