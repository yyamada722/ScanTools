# フォトグラメトリ仕様書

## 概要

フォトグラメトリ（写真測量）モジュールは、複数の2D画像から3D形状を復元する機能を提供します。SfM（Structure from Motion）とMVS（Multi-View Stereo）技術を用いて、テクスチャ付き高品質3Dモデルを生成します。

## 目的

- 複数画像からの3D形状復元
- カメラポーズの自動推定
- 密なポイントクラウド生成
- テクスチャ付きメッシュ生成
- 低コストで高品質な3Dモデリング

## スコープ

### 対象範囲
- 静的オブジェクトの3D復元
- 単眼カメラ・ステレオカメラ対応
- 屋内・屋外シーン
- 小物から建築物までのスケール対応

### 対象外
- 動的シーンの復元（将来拡張予定）
- リアルタイム処理（バッチ処理のみ）
- 透明・反射オブジェクト（精度低下）

## 機能要件

### 1. 画像入力

#### サポート画像形式
- JPEG、PNG、TIFF、BMP
- RAW形式（CR2、NEF、ARW等）
- 動画からのフレーム抽出（MP4、AVI等）

#### 画像要件
- 最小解像度: 640x480
- 推奨解像度: 1920x1080以上
- カラー画像推奨（グレースケールも可）
- 適切な露出とフォーカス

#### 撮影ガイドライン
```python
class PhotoCaptureGuidelines:
    """撮影ガイドライン"""

    overlap_ratio: float = 0.6      # 画像間オーバーラップ率（60%推奨）
    num_images_min: int = 8         # 最小画像枚数
    num_images_recommended: int = 30 # 推奨画像枚数
    shooting_pattern: str           # 'circular', 'grid', 'freeform'
    distance_variation: bool = True  # 距離の変化を推奨
    angle_variation: bool = True     # 角度の変化を推奨
```

### 2. カメラキャリブレーション

#### 内部パラメータ
```python
class CameraIntrinsics:
    """カメラ内部パラメータ"""

    focal_length: tuple         # 焦点距離 (fx, fy) [pixels]
    principal_point: tuple      # 主点 (cx, cy) [pixels]
    distortion_coeffs: list     # 歪み係数 [k1, k2, p1, p2, k3]
    image_size: tuple           # 画像サイズ (width, height)
```

#### キャリブレーション方法
- **自動キャリブレーション**: SfMプロセス中に推定
- **事前キャリブレーション**: チェッカーボード等を使用
- **EXIF情報の活用**: カメラメーカー・モデルから推定

### 3. SfM (Structure from Motion)

#### 処理フロー
```
画像入力 → 特徴点抽出 → 特徴点マッチング → カメラポーズ推定 →
疎なポイントクラウド → バンドル調整 → カメラパラメータ最適化
```

#### 特徴点抽出
```python
class FeatureExtractor:
    """特徴点抽出器"""

    algorithm: str              # 'SIFT', 'SURF', 'ORB', 'AKAZE'
    num_features: int = 8000    # 最大特徴点数
    edge_threshold: int = 10     # エッジ閾値
    contrast_threshold: float = 0.04  # コントラスト閾値
```

サポートアルゴリズム:
- **SIFT** (Scale-Invariant Feature Transform): 高精度、低速
- **SURF** (Speeded Up Robust Features): 中精度、中速
- **ORB** (Oriented FAST and Rotated BRIEF): 低精度、高速
- **AKAZE**: 中～高精度、中速

#### 特徴点マッチング
```python
class FeatureMatcher:
    """特徴点マッチング"""

    method: str                 # 'brute_force', 'flann'
    ratio_test_threshold: float = 0.8  # Lowe's ratio test
    cross_check: bool = True     # クロスチェック有効化
    min_matches: int = 15        # 最小マッチ数
```

#### カメラポーズ推定
- **初期化**: Essential Matrix / Fundamental Matrix推定
- **インクリメンタルSfM**: 逐次的にカメラを追加
- **グローバルSfM**: 全カメラを同時に推定（オプション）
- **バンドル調整**: 再投影誤差の最小化

### 4. MVS (Multi-View Stereo)

#### 処理フロー
```
SfM結果 → 深度マップ推定 → 深度マップ融合 → 密なポイントクラウド
```

#### 深度マップ推定
```python
class DepthMapEstimator:
    """深度マップ推定"""

    window_size: int = 5         # ウィンドウサイズ
    min_depth: float = 0.1       # 最小深度 (m)
    max_depth: float = 100.0     # 最大深度 (m)
    num_samples: int = 256       # サンプリング数
    geometric_consistency: bool = True  # 幾何整合性チェック
```

アルゴリズム:
- **PatchMatch MVS**: 高品質、中速
- **SGM (Semi-Global Matching)**: 中品質、高速
- **Plane Sweep**: 基本的なアプローチ

#### ポイントクラウド生成
- 深度マップからのポイント投影
- カラー情報の付与
- フィルタリング（幾何整合性、信頼度）

### 5. メッシュ生成

#### サーフェス再構築
- **Poisson Surface Reconstruction**: スムーズな表面
- **Delaunay Triangulation**: 詳細な表面
- **Screen Poisson**: 大規模データ対応

#### メッシュ最適化
```python
class MeshOptimization:
    """メッシュ最適化"""

    decimation_ratio: float = 0.5    # 簡略化率
    smoothing_iterations: int = 3     # スムーズィング回数
    remove_small_components: bool = True  # 小コンポーネント削除
    min_component_size: int = 1000    # 最小コンポーネントサイズ
```

### 6. テクスチャマッピング

#### テクスチャ生成
```python
class TextureMapper:
    """テクスチャマッパー"""

    texture_size: int = 4096         # テクスチャサイズ
    texture_format: str = 'jpg'      # 'jpg', 'png'
    blending_mode: str = 'multiband' # 'average', 'multiband'
    color_correction: bool = True    # 色補正
```

#### 処理フロー
```
メッシュ + 画像 → UV展開 → 可視性判定 → テクスチャ投影 →
シーム処理 → 色調整 → テクスチャ画像
```

## データフロー

### 全体フロー
```
[画像入力]
    ↓
[前処理] ← EXIF読み込み、リサイズ
    ↓
[特徴点抽出] ← SIFT/ORB等
    ↓
[特徴点マッチング] ← 画像ペア間
    ↓
[SfM] ← カメラポーズ・疎な点群推定
    ↓
[MVS] ← 密な点群生成
    ↓
[メッシュ生成] ← サーフェス再構築
    ↓
[テクスチャマッピング] ← UV展開・投影
    ↓
[出力] → PLY, OBJ, GLTF
```

## 非機能要件

### パフォーマンス
- 画像数30枚、解像度1920x1080での処理時間: 10-30分（CPU）
- GPU加速による高速化（2-10倍）
- 大規模データセット対応（100枚以上）

### 精度
- 相対精度: < 1% （対象サイズに対して）
- 絶対精度: スケール情報が必要
- 再投影誤差: < 1 pixel

### メモリ使用量
- 画像数30枚（1920x1080）: 2-4GB
- 大規模データセット（100枚以上）: 8-16GB以上

## API仕様

### 基本的な使用例
```python
from scantools.photogrammetry import PhotogrammetryPipeline

# パイプラインの初期化
pipeline = PhotogrammetryPipeline(
    image_dir="images/",
    output_dir="output/",
    quality="high"  # 'low', 'medium', 'high', 'ultra'
)

# カメラキャリブレーション（オプション）
pipeline.set_camera_intrinsics(
    focal_length=(2000, 2000),
    principal_point=(1000, 750),
    distortion=[0.1, -0.05, 0, 0, 0]
)

# SfM実行
sfm_result = pipeline.run_sfm(
    feature_type='SIFT',
    matching_strategy='exhaustive'  # 'exhaustive', 'sequential', 'vocab_tree'
)

print(f"Reconstructed {sfm_result.num_cameras} cameras")
print(f"Sparse point cloud: {sfm_result.num_points} points")

# MVS実行
mvs_result = pipeline.run_mvs(
    algorithm='patchmatch',
    depth_map_quality='high'
)

print(f"Dense point cloud: {mvs_result.num_points} points")

# メッシュ生成
mesh = pipeline.generate_mesh(
    method='poisson',
    depth=10
)

# テクスチャマッピング
textured_mesh = pipeline.texture_mesh(
    mesh,
    texture_size=4096
)

# 保存
textured_mesh.save("output/model.obj")
pipeline.save_project("output/project.json")
```

### クラス構造
```python
class PhotogrammetryPipeline:
    """フォトグラメトリパイプライン"""

    def __init__(self, image_dir: str, output_dir: str, quality: str):
        pass

    def set_camera_intrinsics(self, **kwargs) -> None:
        """カメラ内部パラメータ設定"""
        pass

    def run_sfm(self, **kwargs) -> SfMResult:
        """SfM実行"""
        pass

    def run_mvs(self, **kwargs) -> MVSResult:
        """MVS実行"""
        pass

    def generate_mesh(self, **kwargs) -> Mesh:
        """メッシュ生成"""
        pass

    def texture_mesh(self, mesh: Mesh, **kwargs) -> TexturedMesh:
        """テクスチャマッピング"""
        pass

    def save_project(self, filepath: str) -> None:
        """プロジェクト保存"""
        pass

    def load_project(self, filepath: str) -> None:
        """プロジェクト読み込み"""
        pass
```

## エラーハンドリング

### エラー種別
1. **画像エラー**
   - 画像読み込み失敗
   - EXIF情報なし
   - 画像品質不良

2. **処理エラー**
   - 特徴点不足
   - マッチング失敗
   - カメラポーズ推定失敗
   - メモリ不足

3. **品質エラー**
   - 再投影誤差大
   - ポイントクラウド疎
   - メッシュ生成失敗

### エラー処理方針
- 画像単位でのエラーは警告（スキップ可能）
- 致命的エラーは例外をスロー
- 中間結果の保存（処理継続可能）
- 詳細なログ出力

## 品質評価

### 評価指標
```python
class QualityMetrics:
    """品質評価指標"""

    # SfM
    num_registered_images: int          # 登録画像数
    num_sparse_points: int              # 疎な点群数
    mean_reprojection_error: float      # 平均再投影誤差
    median_triangulation_angle: float   # 三角測量角の中央値

    # MVS
    num_dense_points: int               # 密な点群数
    point_density: float                # 点密度 (points/cm²)
    coverage_ratio: float               # カバレッジ率

    # メッシュ
    num_vertices: int                   # 頂点数
    num_faces: int                      # 面数
    watertight: bool                    # 水密性
```

## テスト要件

### 単体テスト
- 特徴点抽出・マッチング
- カメラキャリブレーション
- 幾何計算（Essential Matrix等）

### 統合テスト
- エンドツーエンドパイプライン
- 様々なデータセットでの動作確認
- 品質評価

### 性能テスト
- 処理時間測定
- メモリ使用量
- スケーラビリティ

## ベストプラクティス

### 撮影のコツ
1. **オーバーラップ**: 60-80%のオーバーラップを確保
2. **撮影角度**: 多様な角度から撮影
3. **照明**: 均一な照明、影を避ける
4. **フォーカス**: シャープな画像
5. **動かない**: ぶれないように撮影

### パラメータ調整
- 低品質データ: 特徴点数を増やす、閾値を下げる
- 高速処理: 画像リサイズ、特徴点数を減らす
- 高品質出力: 高解像度、高depth値

## 将来拡張

- リアルタイム処理（SLAM連携）
- 動的シーン対応
- ニューラルネットワークベースのMVS
- LiDARとのフュージョン
- クラウド処理対応

## 参照

### 関連ドキュメント
- [3Dスキャン仕様書概要](./overview.md)
- [キャリブレーション仕様](./calibration.md)
- [メッシュ生成仕様](./mesh-generation.md)
- [テクスチャマッピング仕様](./texture-mapping.md)

### 外部リソース
- [COLMAP Documentation](https://colmap.github.io/)
- [OpenMVG](https://github.com/openMVG/openMVG)
- [Multi-View Geometry (Hartley & Zisserman)](https://www.robots.ox.ac.uk/~vgg/hzbook/)

## バージョン履歴

| バージョン | 日付 | 変更内容 |
|-----------|------|---------|
| 1.0.0 | 2025-11-05 | 初版作成 |
