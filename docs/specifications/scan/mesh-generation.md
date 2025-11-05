# メッシュ生成仕様書

## 概要

メッシュ生成モジュールは、ポイントクラウドから3Dメッシュ（サーフェス）を生成する機能を提供します。

## 目的

- ポイントクラウドからのサーフェス再構築
- メッシュ最適化と簡略化
- 水密メッシュの生成
- 穴埋め処理

## 主要機能

### 1. サーフェス再構築

#### Poisson Surface Reconstruction
```python
def poisson_reconstruction(
    pointcloud: PointCloud,
    depth: int = 10,
    scale: float = 1.1,
    linear_fit: bool = False
) -> Mesh:
    """Poisson サーフェス再構築"""
    pass
```

特徴:
- スムーズな表面
- 水密メッシュ
- ノイズに強い

#### Ball Pivoting Algorithm (BPA)
```python
def ball_pivoting(
    pointcloud: PointCloud,
    radii: list = [0.005, 0.01, 0.02, 0.04]
) -> Mesh:
    """Ball Pivoting アルゴリズム"""
    pass
```

特徴:
- 詳細な表面
- 非水密の場合あり
- 高速

#### Delaunay Triangulation
- 2.5D再構築
- Alpha shapes

### 2. メッシュ最適化

#### 簡略化
```python
def simplify_mesh(
    mesh: Mesh,
    target_triangles: int = 100000
) -> Mesh:
    """メッシュ簡略化（Quadric decimation）"""
    pass
```

#### スムーズィング
```python
def smooth_mesh(
    mesh: Mesh,
    iterations: int = 5,
    lambda_filter: float = 0.5
) -> Mesh:
    """Laplacian スムーズィング"""
    pass
```

### 3. メッシュ修復

- 穴検出と穴埋め
- 非多様体エッジの修正
- 自己交差の除去
- 重複頂点の統合

### 4. メッシュ解析

```python
class MeshAnalyzer:
    """メッシュ解析"""

    def is_watertight(mesh: Mesh) -> bool:
        """水密性チェック"""

    def get_surface_area(mesh: Mesh) -> float:
        """表面積計算"""

    def get_volume(mesh: Mesh) -> float:
        """体積計算（水密メッシュのみ）"""

    def check_manifold(mesh: Mesh) -> bool:
        """多様体チェック"""
```

## データフロー

```
ポイントクラウド（法線付き）
    ↓
[サーフェス再構築] ← Poisson/BPA/Delaunay
    ↓
[メッシュクリーニング] ← 孤立三角形削除
    ↓
[メッシュ修復] ← 穴埋め
    ↓
[メッシュ最適化] ← 簡略化/スムーズィング
    ↓
最終メッシュ
```

## API例

```python
from scantools.mesh import MeshGenerator

generator = MeshGenerator()

# ポイントクラウド読み込み
cloud = generator.load_pointcloud("cloud.ply")

# 法線推定（必要な場合）
cloud = generator.estimate_normals(cloud)

# Poisson再構築
mesh = generator.poisson_reconstruction(cloud, depth=10)

# メッシュ簡略化
mesh = generator.simplify(mesh, target_triangles=50000)

# 保存
generator.save(mesh, "model.obj")
```

## 出力形式

- OBJ (+ MTL)
- STL (ASCII/Binary)
- PLY (ASCII/Binary)
- GLTF/GLB
- OFF

## パフォーマンス

- 100万点からのPoisson再構築: 10-60秒
- depth値に応じて処理時間が変化
- メモリ使用量: 点群サイズの2-5倍

## 品質評価

```python
# 水密性チェック
is_watertight = mesh.is_watertight()

# 統計情報
print(f"Vertices: {len(mesh.vertices)}")
print(f"Triangles: {len(mesh.triangles)}")
print(f"Surface area: {mesh.get_surface_area()}")
if is_watertight:
    print(f"Volume: {mesh.get_volume()}")
```

## 参照

- [3Dスキャン仕様書概要](./overview.md)
- [ポイントクラウド処理仕様](./pointcloud-processing.md)

## バージョン履歴

| バージョン | 日付 | 変更内容 |
|-----------|------|---------|
| 1.0.0 | 2025-11-05 | 初版作成 |
