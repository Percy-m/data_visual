-- visualization_results
-- 存储每个可视化作业的输出目录与统计信息
-- job_id 来自环境变量 JOB_ID，与外部作业主表对应
CREATE TABLE visualization_results (
    job_id             VARCHAR(128)  NOT NULL                COMMENT '作业唯一标识，对应外部 job 主表',
    output_dir         VARCHAR(512)  NOT NULL                COMMENT 'S3 输出根目录，具体图片路径由命名规则拼接得出',
    feature_count      INT           NOT NULL                COMMENT '特征数量',
    sample_count       BIGINT        NOT NULL                COMMENT '样本数量',
    feature_statistics JSON          NOT NULL                COMMENT '各特征统计信息，格式见下方说明',
    pca_statistics     JSON          DEFAULT NULL            COMMENT 'PCA 结果，特征数 < 2 时为 NULL，格式见下方说明',
    created_at         DATETIME      NOT NULL
                                     DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (job_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='可视化作业结果';


-- --------------------------------------------------------------------------
-- 图片路径命名规则（output_dir 拼接以下相对路径即可定位具体文件）
-- --------------------------------------------------------------------------
-- histograms/histogram_{feature_name}.png
-- scatter/scatter_{feat_x}_vs_{feat_y}.png
-- heatmaps/heatmap_{feat_x}_vs_{feat_y}.png
-- scatter/pca_all_features_scatter.png
-- heatmaps/pca_all_features_heatmap.png
--
-- 注：feature_name / feat_x / feat_y 中的 "/" 和空格均替换为 "_"
-- --------------------------------------------------------------------------


-- --------------------------------------------------------------------------
-- feature_statistics 字段 JSON 格式示例
-- --------------------------------------------------------------------------
-- {
--   "speed": {
--     "count": 10000,
--     "mean":  0.5231,
--     "std":   0.1872,
--     "min":   0.0013,
--     "max":   0.9987,
--     "p25":   0.3814,
--     "p50":   0.5193,
--     "p75":   0.6681
--   },
--   "velocity": {
--     "count": 10000,
--     "mean":  1.2043,
--     "std":   0.3156,
--     "min":   0.1200,
--     "max":   2.9800,
--     "p25":   0.9821,
--     "p50":   1.1974,
--     "p75":   1.4102
--   }
-- }
-- --------------------------------------------------------------------------


-- --------------------------------------------------------------------------
-- pca_statistics 字段 JSON 格式示例
-- --------------------------------------------------------------------------
-- {
--   "components": [
--     { "index": 0, "label": "PC1", "explained_variance_ratio": 0.7324 },
--     { "index": 1, "label": "PC2", "explained_variance_ratio": 0.1853 }
--   ],
--   "total_explained_variance": 0.9177,
--   "is_actual_pca": true
-- }
--
-- 注：is_actual_pca = false 表示特征数不足，未真正执行 PCA（补零处理）
--     此时 explained_variance_ratio 各字段为 null
-- --------------------------------------------------------------------------