"""
data_processor.py
-----------------
负责从流式解析结果中提取特征矩阵，并提供 PCA 降维能力。

职责：
1. 将每条记录的多维特征值聚合为标量（dimension > 1 时取均值）
2. 构建 {feature_name -> np.ndarray} 的特征字典
3. 对所有特征构成的矩阵执行 PCA 降至 2D
"""

from __future__ import annotations

from collections import defaultdict
from typing import Any, Dict, Generator, List, Tuple

import numpy as np
from sklearn.decomposition import PCA


def build_feature_matrix(
    records: Generator[List[Dict[str, Any]], None, None]
) -> Dict[str, np.ndarray]:
    """
    遍历所有记录，将每个特征的值聚合为标量后，
    返回 {feature_name: ndarray(shape=[N])} 字典。

    dimension == 1 时直接取 value[0]；
    dimension > 1  时取 value 数组的均值。

    Args:
        records: stream_feature_records() 的生成器

    Returns:
        各特征名到标量数组的映射
    """
    raw: Dict[str, list] = defaultdict(list)

    for feature_list in records:
        for feat in feature_list:
            name: str = feat["name"]
            value: List[float] = feat["value"]
            dimension: int = feat.get("dimension", len(value))

            if dimension == 1:
                scalar = float(value[0])
            else:
                scalar = float(np.mean(value[:dimension]))

            raw[name].append(scalar)

    return {name: np.array(vals, dtype=np.float64) for name, vals in raw.items()}


def compute_feature_statistics(
    feature_matrix: Dict[str, np.ndarray],
) -> Dict[str, Dict[str, Any]]:
    """
    计算各特征的统计信息，结果可直接序列化为 feature_statistics JSON 字段。

    Args:
        feature_matrix: build_feature_matrix() 的返回值

    Returns:
        {feature_name: {count, mean, std, min, max, p25, p50, p75}}
    """
    result: Dict[str, Dict[str, Any]] = {}
    for name, arr in feature_matrix.items():
        p25, p50, p75 = np.percentile(arr, [25, 50, 75])
        result[name] = {
            "count": int(len(arr)),
            "mean":  round(float(np.mean(arr)), 6),
            "std":   round(float(np.std(arr)),  6),
            "min":   round(float(np.min(arr)),  6),
            "max":   round(float(np.max(arr)),  6),
            "p25":   round(float(p25), 6),
            "p50":   round(float(p50), 6),
            "p75":   round(float(p75), 6),
        }
    return result


def compute_pca(
    feature_matrix: Dict[str, np.ndarray],
    n_components: int = 2,
) -> Tuple[np.ndarray, np.ndarray, List[str]]:
    """
    将多个特征列拼成矩阵并执行 PCA 降维。

    当特征数量 <= n_components 时，直接返回原始矩阵（补零至 n_components 列），
    explained_variance_ratio 全部填 NaN 表示无实际降维。

    Args:
        feature_matrix: build_feature_matrix() 的返回值
        n_components:   目标维度，默认 2

    Returns:
        (X_reduced, explained_variance_ratio, feature_names)
        X_reduced shape = (N, n_components)
    """
    feature_names = list(feature_matrix.keys())
    X = np.column_stack([feature_matrix[n] for n in feature_names])  # (N, F)

    n_features = X.shape[1]
    if n_features <= n_components:
        # 不需要降维：直接 pad 至 n_components 列
        pad = np.zeros((X.shape[0], n_components - n_features))
        X_reduced = np.hstack([X, pad]) if n_features < n_components else X
        explained = np.full(n_components, np.nan)
        return X_reduced, explained, feature_names

    pca = PCA(n_components=n_components)
    X_reduced = pca.fit_transform(X)
    return X_reduced, pca.explained_variance_ratio_, feature_names
