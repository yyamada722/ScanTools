# ScanTools

3Dスキャンツールの階層的なコレクション

## 概要

ScanToolsは、LiDAR、フォトグラメトリ、構造化光などの各種3Dスキャン技術を階層的に整理した統合3Dスキャンフレームワークです。

## プロジェクト構造

```
ScanTools/
├── docs/                       # ドキュメント
│   ├── specifications/        # 仕様書
│   │   └── scan/             # 3Dスキャン仕様書
│   └── user-guide/           # ユーザーガイド
├── src/                       # ソースコード
│   └── scantools/
│       ├── lidar/            # LiDARスキャン
│       ├── photogrammetry/   # フォトグラメトリ
│       ├── structured_light/ # 構造化光スキャン
│       ├── pointcloud/       # ポイントクラウド処理
│       ├── mesh/             # メッシュ生成
│       ├── texture/          # テクスチャマッピング
│       ├── calibration/      # キャリブレーション
│       └── utils/            # ユーティリティ
└── tests/                     # テストコード
```

## ドキュメント

### 仕様書

詳細な仕様書は以下を参照してください：

- [3Dスキャン仕様書概要](docs/specifications/scan/overview.md)
- [LiDARスキャン仕様](docs/specifications/scan/lidar-scanning.md)
- [フォトグラメトリ仕様](docs/specifications/scan/photogrammetry.md)
- [構造化光スキャン仕様](docs/specifications/scan/structured-light.md)
- [ポイントクラウド処理仕様](docs/specifications/scan/pointcloud-processing.md)
- [メッシュ生成仕様](docs/specifications/scan/mesh-generation.md)

## 機能

### LiDARスキャン
- レーザー測距による高精度3Dスキャン
- リアルタイムポイントクラウド生成
- 長距離・高速スキャン対応

### フォトグラメトリ
- 複数画像からの3D復元
- テクスチャ付き高品質モデル生成
- カメラキャリブレーション

### 構造化光スキャン
- パターン投影による3Dキャプチャ
- 高精度表面形状測定
- 小～中規模オブジェクト対応

### ポイントクラウド処理
- ノイズ除去・フィルタリング
- ダウンサンプリング
- レジストレーション（位置合わせ）
- セグメンテーション

### メッシュ生成
- ポイントクラウドからのメッシュ化
- サーフェス再構築
- メッシュ最適化・簡略化

### テクスチャマッピング
- UV展開
- テクスチャ投影
- マルチテクスチャ合成

## インストール

```bash
pip install -r requirements.txt
```

## 使用方法

詳細な使用方法については[ユーザーガイド](docs/user-guide/)を参照してください。

## ライセンス

MIT License
