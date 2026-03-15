"""
CLI 入口 -- 串联 加载 -> 处理 -> 可视化 流程。

用法:
    python -m trajectory_analyzer.main data.json
    python -m trajectory_analyzer.main data.json --output charts --bins 30
"""

import argparse
import time
from pathlib import Path

from .loader import load_trajectories
from .processor import extract_features
from .visualizer import plot_distribution, plot_scatter, plot_heatmap


def run(json_path: str, output_dir: str = "output", bins: int = 50, heatmap_mode: str = "hist2d") -> None:
    print(f"[1/3] 加载数据: {json_path}")
    t0 = time.time()
    trajectories = load_trajectories(json_path)
    print(f"      完成，共 {len(trajectories)} 条轨迹 ({time.time() - t0:.1f}s)")

    print("[2/3] 提取特征 ...")
    features = extract_features(trajectories)
    print(f"      有效特征: {len(features)} 条")

    print(f"[3/3] 生成可视化 -> {output_dir}/")
    hist_paths = plot_distribution(features, output_dir=output_dir, bins=bins)
    scatter_path = plot_scatter(features, output_dir=output_dir)
    heatmap_path = plot_heatmap(features, output_dir=output_dir, bins=bins, mode=heatmap_mode)

    print("      生成文件:")
    for p in [*hist_paths, scatter_path, heatmap_path]:
        print(f"        - {p}")
    print("完成。")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="轨迹 JSON 数据分析与可视化工具"
    )
    parser.add_argument("json_path", help="输入 JSON 文件路径")
    parser.add_argument("--output", default="output", help="图片输出目录 (默认: output)")
    parser.add_argument("--bins", type=int, default=50, help="柱状图分箱数 (默认: 50)")
    parser.add_argument("--heatmap-mode", choices=["hist2d", "hexbin"], default="hist2d",
                        help="热力图模式: hist2d(默认) 或 hexbin")
    args = parser.parse_args()

    run(args.json_path, output_dir=args.output, bins=args.bins, heatmap_mode=args.heatmap_mode)


if __name__ == "__main__":
    main()
