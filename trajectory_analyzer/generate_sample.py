"""生成示例 JSON 数据，用于测试。"""

import json
import random
from datetime import datetime, timedelta
from pathlib import Path


def generate(output_path: str = "sample_data.json", n_trajectories: int = 500) -> None:
    data = {}
    for i in range(n_trajectories):
        tid = f"traj_{i:05d}"
        start = datetime(2025, 1, 1) + timedelta(days=random.randint(0, 180))
        n_points = random.randint(1, 200)
        points = []
        t = start
        for _ in range(n_points):
            t += timedelta(minutes=random.randint(1, 120))
            station_id = str(random.randint(100000, 999999))
            points.append([t.strftime("%Y-%m-%d %H:%M:%S"), station_id])
        data[tid] = points

    Path(output_path).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    print(f"已生成 {output_path} ({n_trajectories} 条轨迹)")


if __name__ == "__main__":
    generate()
