# スケール調整ツール (Scale Alignment Tool)

3Dスキャンデータのスケールを基準オブジェクトとの比較により正確に校正するためのツールです。文化財・美術品のデジタル化において、測定精度の管理と品質保証を実現します。

## 目的

3Dスキャン作業において、以下の課題を解決します：

- スキャンデータの実寸との整合性確認
- 複数スキャンセッション間でのスケール統一
- 機器校正状態の検証
- 品質管理基準への準拠確認

## 主な機能

### 1. 基準オブジェクト管理
- ISO認証済み標準スケールバー
- 校正用キューブ
- カスタム基準オブジェクト
- 校正証明書番号の記録

### 2. スケール測定
- 3D空間内の2点間距離測定
- 複数測定点による平均化
- 測定者・タイムスタンプ記録
- 測定ノートの保存

### 3. 精度分析
- スケール係数の自動計算
- 誤差率の統計分析
- 3段階の精度レベル設定
  - **高精度 (high)**: ±0.5% - 貴重な文化財向け
  - **標準精度 (medium)**: ±1.0% - 一般的な美術品向け
  - **低精度 (low)**: ±2.0% - 大型オブジェクト向け

### 4. レポート生成
- JSON形式での詳細レポート出力
- 測定履歴の保存
- 品質チェック結果
- 推奨対応事項

### 5. CSVバッチ処理 🆕
- CSVファイルから測定データを一括インポート
- 測定データのCSVエクスポート
- 大量の測定を効率的に処理
- 他のツールとの連携が容易

### 6. 単位変換対応 🆕
- mm（ミリメートル）
- cm（センチメートル）
- inch（インチ）
- CSVインポート/エクスポート時に自動変換

### 7. 強化されたエラー処理 🆕
- 詳細なバリデーションチェック
- 分かりやすいエラーメッセージ
- データ整合性の自動検証
- 異常値の早期検出

## インストール

### 必要要件
- Python 3.7以上
- 標準ライブラリのみ使用（追加パッケージ不要）

### セットアップ
```bash
# リポジトリのクローン
git clone <repository-url>
cd ScanTools

# 実行権限の付与
chmod +x scale_alignment_tool.py
```

## 使用方法

### 基本的な使い方

#### 1. 設定ファイルの作成
デフォルト設定ファイルを生成：
```bash
python scale_alignment_tool.py --init-config my_config.json
```

生成された`my_config.json`を編集して、使用する基準オブジェクトを設定できます。

#### 2. 対話モードでの測定
```bash
python scale_alignment_tool.py --interactive --precision high
```

対話モードでは以下の情報を入力します：
1. 基準オブジェクトの選択
2. 測定者名
3. 測定点の座標（始点と終点のXYZ座標）
4. 備考（任意）

#### 3. レポート出力
```bash
python scale_alignment_tool.py --interactive --precision medium --output report.json
```

### コマンドライン オプション

| オプション | 短縮形 | 説明 |
|----------|--------|------|
| `--config <path>` | `-c` | 設定ファイルのパス |
| `--init-config <path>` | - | デフォルト設定ファイルを作成 |
| `--interactive` | `-i` | 対話モードで実行 |
| `--precision <level>` | - | 精度レベル (high/medium/low) |
| `--output <path>` | `-o` | JSONレポート出力先 |
| `--import-csv <path>` | - | 🆕 CSVファイルから測定データをインポート |
| `--export-csv <path>` | - | 🆕 測定データをCSVファイルにエクスポート |
| `--unit <unit>` | - | 🆕 CSV使用時の単位 (mm/cm/inch、デフォルト: mm) |
| `--operator <name>` | - | 🆕 測定者名（CSVインポート時） |

## 使用例

### 例1: 仏像スキャンの品質確認

```bash
# 高精度モードで測定
python scale_alignment_tool.py --interactive --precision high --output buddha_scan_report.json
```

対話モードでの入力例：
```
利用可能な基準オブジェクト:
1. standard_scale_bar_100mm: 100.0mm - 標準スケールバー 100mm（ISO認証）
2. standard_scale_bar_50mm: 50.0mm - 標準スケールバー 50mm（ISO認証）

基準オブジェクトを選択 (番号): 1
測定者名: 山田太郎

測定ペア 1:
  点1:
    X座標: 150.5
    Y座標: 200.3
    Z座標: 50.0
  点2:
    X座標: 250.3
    Y座標: 200.5
    Z座標: 50.2
  → 測定距離: 99.850mm

追加の測定ペアを入力しますか？ (y/n): y

測定ペア 2:
  点1:
    X座標: 150.0
    Y座標: 100.0
    Z座標: 50.0
  点2:
    X座標: 150.2
    Y座標: 200.1
    Z座標: 50.1
  → 測定距離: 100.120mm

追加の測定ペアを入力しますか？ (y/n): n

備考（任意）: スキャン直後の品質確認
```

### 出力結果例

```
============================================================
スケール調整分析結果
============================================================

補正係数: 1.001350
誤差率: ±0.270%
品質チェック: 合格 ✓

✓ スケール調整が精度基準（±0.5%）を満たしています
  補正係数: 1.001350
  最大誤差: ±0.270%

平均誤差: ±0.135%
測定回数: 2回

============================================================
```

### 例2: 大型彫刻の標準精度確認

```bash
python scale_alignment_tool.py \
  --config museum_config.json \
  --interactive \
  --precision medium \
  --output sculpture_report.json
```

### 例3: 設定ファイルのカスタマイズ

`custom_config.json`:
```json
{
  "reference_objects": [
    {
      "name": "museum_special_bar",
      "actual_size_mm": 300.0,
      "description": "博物館専用大型スケールバー",
      "certification": "MUSEUM-2024-SPECIAL-001"
    },
    {
      "name": "artifact_gauge_50mm",
      "actual_size_mm": 50.0,
      "description": "文化財用精密ゲージ",
      "certification": "HERITAGE-CAL-2024-050"
    }
  ]
}
```

使用：
```bash
python scale_alignment_tool.py --config custom_config.json --interactive
```

### 例4: CSVファイルから一括インポート 🆕

#### CSVファイルの準備（`measurements.csv`）:
```csv
reference_object,x1,y1,z1,x2,y2,z2,notes
standard_scale_bar_100mm,150.5,200.3,50.0,250.3,200.5,50.2,スキャナー正面
standard_scale_bar_100mm,150.0,100.0,50.0,150.2,200.1,50.1,スキャナー左側
calibration_cube_100mm,0.0,0.0,0.0,100.05,0.1,0.0,キューブX軸
```

#### 実行:
```bash
python scale_alignment_tool.py \
  --import-csv measurements.csv \
  --operator "山田太郎" \
  --precision high \
  --output report.json
```

出力:
```
✓ CSV インポート完了: 3件の測定を追加
============================================================
スケール調整分析結果
============================================================
補正係数: 1.000166
誤差率: ±0.183%
品質チェック: 合格 ✓
...
✓ レポート出力完了: report.json
```

### 例5: 単位変換（インチ単位のCSV） 🆕

```bash
# インチ単位のCSVをインポート（自動的にmmに変換）
python scale_alignment_tool.py \
  --import-csv measurements_inch.csv \
  --unit inch \
  --operator "John Smith" \
  --precision medium \
  --output report.json
```

### 例6: 測定データのCSVエクスポート 🆕

```bash
# 対話モードで測定後、CSVにエクスポート
python scale_alignment_tool.py \
  --interactive \
  --precision high \
  --output report.json \
  --export-csv exported_measurements.csv \
  --unit cm
```

出力:
```
✓ CSV エクスポート完了: exported_measurements.csv
```

生成される`exported_measurements.csv`:
```csv
reference_object,x1,y1,z1,x2,y2,z2,measured_size_mm,actual_size_mm,scale_factor,timestamp,operator,notes
standard_scale_bar_100mm,15.05,20.03,5.0,25.03,20.05,5.02,99.8,100.0,1.002,2025-11-05T10:30:00,山田太郎,測定1
```

### 例7: 3Dスキャンソフトウェアとの連携 🆕

CloudCompareから座標を取得してCSV化し、スケール調整：

```bash
# 1. CloudCompareで測定点を取得
# 2. CSVファイルに記録
# 3. スケール調整ツールで分析
python scale_alignment_tool.py \
  --import-csv cloudcompare_measurements.csv \
  --operator "文化財担当者" \
  --precision high \
  --output cloudcompare_report.json

# 詳細は INTEGRATION_GUIDE.md を参照
```

## レポート形式

生成されるJSONレポートの構造：

```json
{
  "report_info": {
    "created": "2025-11-05T10:30:00",
    "tool_version": "1.0.0",
    "measurement_count": 2
  },
  "alignment_result": {
    "original_scale_factor": 1.0,
    "corrected_scale_factor": 1.00135,
    "error_percentage": 0.27,
    "quality_check_passed": true,
    "recommendation": "✓ スケール調整が精度基準（±0.5%）を満たしています..."
  },
  "measurements": [
    {
      "reference_object": "standard_scale_bar_100mm",
      "measured_size_mm": 99.85,
      "actual_size_mm": 100.0,
      "scale_factor": 1.0015,
      "timestamp": "2025-11-05T10:25:30",
      "operator": "山田太郎",
      "notes": "スキャン直後の品質確認",
      "point_count": 1
    }
  ]
}
```

## ワークフロー統合

### 3Dスキャン作業フローへの組み込み

#### スキャン前
1. 基準オブジェクトをスキャン対象物の近くに配置
2. 基準オブジェクトの実寸を確認・記録
3. 設定ファイルに基準オブジェクト情報を登録

#### スキャン実施中
1. 対象物と基準オブジェクトを同時にスキャン
2. 基準オブジェクトがスキャンデータに含まれることを確認

#### スキャン後
1. スキャンソフトウェアで基準オブジェクトの両端座標を測定
2. 本ツールで測定データを入力・分析
3. 精度基準を満たしているか確認
4. 必要に応じてスケール係数を記録・適用

#### 品質管理
1. レポートをスキャンセッション記録に保管
2. 誤差が基準を超えた場合は再スキャン検討
3. 定期的な機器校正スケジュールに反映

## 精度基準の選択ガイド

### 高精度 (±0.5%)
**使用対象:**
- 国宝・重要文化財
- 精密な寸法記録が必要な考古学資料
- 修復・復元の基準データ

**要件:**
- ISO認証済み基準オブジェクト
- 環境管理された測定室
- 定期的な機器校正（3ヶ月以内）

### 標準精度 (±1.0%)
**使用対象:**
- 一般的な美術品・工芸品
- 展示用3Dモデル
- 教育・研究用データ

**要件:**
- 校正済み基準オブジェクト
- 安定した測定環境
- 定期的な機器校正（6ヶ月以内）

### 低精度 (±2.0%)
**使用対象:**
- 大型建造物・彫刻
- 環境全体のスキャン
- プレビュー・概算用データ

**要件:**
- 基準オブジェクトの使用
- 一般的な測定環境

## トラブルシューティング

### 誤差が大きい場合（>2%）

**原因と対策:**

1. **機器の校正不良**
   - 対策: 専門業者による機器校正を実施
   - 頻度: メーカー推奨に従う

2. **基準オブジェクトの配置不良**
   - 対策: スキャン対象物の近く、スキャナーと平行に配置
   - 確認: 基準オブジェクトが明瞭にスキャンされているか

3. **測定点の選択ミス**
   - 対策: 基準オブジェクトの明確なエッジを選択
   - 複数の測定点で平均化

4. **環境要因**
   - 振動、温度変化、照明変化を最小化
   - 安定した環境での測定を推奨

### 測定点が取得できない

**解決方法:**
- スキャンデータのクリーニング・ノイズ除去
- スキャン解像度の向上
- 基準オブジェクトの反射特性確認

## ベストプラクティス

1. **複数回の測定**
   - 最低3回以上の独立した測定を実施
   - 異なる位置・方向での測定

2. **基準オブジェクトの選択**
   - スキャン対象物の大きさに応じた適切なサイズ
   - 校正証明書のある基準オブジェクト使用

3. **記録の保管**
   - 各スキャンセッションのレポート保存
   - 測定者・日時・条件の記録

4. **定期的な検証**
   - 機器校正後の確認測定
   - 長期プロジェクトでの定期チェック

## 参考資料

- `3d-scan-guidelines.md` - 3Dスキャン実施ガイドライン
- `config.example.json` - 設定ファイル例
- `example_measurement.json` - 測定データ例
- **`INTEGRATION_GUIDE.md`** 🆕 - **3Dスキャンソフトウェア連携ガイド**
  - CloudCompare、MeshLab、Geomagic、Metashape、RealityCaptureとの連携方法
  - 座標データの抽出・変換スクリプト
  - 単位変換の注意事項
- **`sample_measurements.csv`** 🆕 - CSVフォーマットのサンプルファイル

## ライセンス

このツールはScanToolsプロジェクトの一部です。

## サポート

問題や質問がある場合は、プロジェクトのIssueトラッカーまでご連絡ください。
