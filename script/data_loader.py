"""
data_loader.py
--------------
负责大文件 JSON 的流式解析，逐条 yield 每条记录的 features 列表，
避免将整个文件一次性加载到内存。

输入格式示例：
[
  {"features": {"data": [
      {"name": "name1", "dimension": 1, "value": [0.1]},
      {"name": "name2", "dimension": 3, "value": [0.2, 0.5, 0.7]}
  ]}},
  ...
]
"""

import ijson
from typing import Generator, List, Dict, Any


def stream_feature_records(file_path: str) -> Generator[List[Dict[str, Any]], None, None]:
    """
    流式读取 JSON 文件，逐条 yield 一条记录的 features.data 列表。

    Args:
        file_path: JSON 文件的绝对路径

    Yields:
        每条记录对应的 features 列表，形如：
        [{"name": "name1", "dimension": 1, "value": [0.1]}, ...]
    """
    with open(file_path, "rb") as f:
        for item in ijson.items(f, "item"):
            features = item.get("features", {}).get("data", [])
            if features:
                yield features
