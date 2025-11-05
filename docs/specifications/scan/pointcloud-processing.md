# ポイントクラウド処理仕様書

## 概要

ポイントクラウド処理モジュールは、3Dスキャンで得られた点群データの処理・最適化・解析機能を提供します。

## 目的

- ノイズ除去とフィルタリング
- ダウンサンプリングと最適化
- レジストレーション（位置合わせ）
- セグメンテーション
- 特徴抽出と解析

## 主要機能

### 1. フィルタリング

#### ノイズ除去
```python
class NoiseFilter:
    """ノイズ除去フィルタ"""

    # 統計的外れ値除去
    statistical_outlier_removal(
        nb_neighbors: int = 20,
        std_ratio: float = 2.0
    )

    # Radius外れ値除去
    radius_outlier_removal(
        nb_points: int = 16,
        radius: float = 0.05
    )
```

#### ダウンサンプリング
- Voxel Grid フィルタ
- Uniform サンプリング
- Random サンプリング

### 2. 法線推定

```python
def estimate_normals(
    pointcloud: PointCloud,
    search_radius: float = 0.1,
    max_nn: int = 30
) -> PointCloud:
    """法線ベクトル推定"""
    pass
```

### 3. レジストレーション

#### ICP (Iterative Closest Point)
```python
def icp_registration(
    source: PointCloud,
    target: PointCloud,
    threshold: float = 0.02,
    max_iterations: int = 100
) -> RegistrationResult:
    """ICP位置合わせ"""
    pass
```

#### その他手法
- Point-to-Plane ICP
- Colored ICP
- NDT (Normal Distributions Transform)
- Feature-based registration

### 4. セグメンテーション

- Plane segmentation (RANSAC)
- Euclidean clustering
- Region growing
- Conditional removal

## データフロー

```
生ポイントクラウド
    ↓
[ノイズ除去] ← 統計的/Radius フィルタ
    ↓
[ダウンサンプリング] ← Voxel grid
    ↓
[法線推定]
    ↓
[レジストレーション] ← 複数スキャンの統合
    ↓
[セグメンテーション] ← 領域分割
    ↓
処理済みポイントクラウド
```

## API例

```python
from scantools.pointcloud import PointCloudProcessor

processor = PointCloudProcessor()

# ポイントクラウド読み込み
cloud = processor.load("scan.ply")

# ノイズ除去
cloud = processor.remove_outliers(cloud, method='statistical')

# ダウンサンプリング
cloud = processor.downsample(cloud, voxel_size=0.01)

# 法線推定
cloud = processor.estimate_normals(cloud)

# 保存
processor.save(cloud, "processed.ply")
```

## パフォーマンス

- 100万点の処理: 数秒～数十秒
- GPU加速対応（CUDA）
- マルチスレッド処理

## 参照

- [3Dスキャン仕様書概要](./overview.md)
- [PCL Documentation](https://pointclouds.org/)

## バージョン履歴

| バージョン | 日付 | 変更内容 |
|-----------|------|---------|
| 1.0.0 | 2025-11-05 | 初版作成 |
