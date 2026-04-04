# 3Dスキャンソフトウェア連携ガイド

スケール調整ツールと主要な3Dスキャンソフトウェアとの連携方法を説明します。

## 対応ソフトウェア

1. [CloudCompare](#cloudcompare)
2. [MeshLab](#meshlab)
3. [Geomagic Design X](#geomagic-design-x)
4. [Agisoft Metashape](#agisoft-metashape)
5. [RealityCapture](#realitycapture)

---

## CloudCompare

### 測定点の取得方法

#### 1. 点間距離測定
1. スキャンデータを開く
2. **Tools** → **Point picking** (ショートカット: `Shift + P`)
3. 基準オブジェクトの両端をクリック
4. 画面下部の**Console**に座標が表示される

#### 2. 座標のエクスポート
```
Point #0: (150.5000, 200.3000, 50.0000)
Point #1: (250.3000, 200.5000, 50.2000)
Distance: 99.8500 mm
```

#### 3. CSVへの変換
CloudCompareの座標を以下の形式でCSVに記入：

```csv
reference_object,x1,y1,z1,x2,y2,z2,notes
standard_scale_bar_100mm,150.5,200.3,50.0,250.3,200.5,50.2,CloudCompare測定
```

#### 4. スケール調整ツールでの使用
```bash
python scale_alignment_tool.py --import-csv cloudcompare_measurements.csv --operator "山田太郎"
```

### 一括測定のワークフロー

CloudCompareで複数の測定を行う場合：

1. **Tools** → **Segment** → **Export segments to file**
2. セグメント情報をテキストファイルにエクスポート
3. 座標を抽出してCSV形式に変換（後述のスクリプト使用）

---

## MeshLab

### 測定点の取得方法

#### 1. 頂点座標の確認
1. メッシュを開く
2. **Filters** → **Sampling** → **Point Cloud Simplification**（必要に応じて）
3. **Filters** → **Quality Measure and Computations** → **Per Vertex Quality Stat**

#### 2. 測定モード
1. **Edit** → **PickPoints**
2. 基準オブジェクトの両端をクリック
3. **File** → **Export PickedPoints** → `.pp` ファイルとして保存

#### 3. .ppファイルの形式
```
2
150.500000 200.300000 50.000000
250.300000 200.500000 50.200000
```

#### 4. 変換スクリプト（Python）
```python
# meshlab_to_csv.py
import csv

def convert_pp_to_csv(pp_file, reference_object, output_csv):
    """MeshLabの.ppファイルをCSVに変換"""
    with open(pp_file, 'r') as f:
        lines = f.readlines()
    
    point_count = int(lines[0].strip())
    points = []
    
    for i in range(1, point_count + 1):
        coords = lines[i].strip().split()
        points.append([float(c) for c in coords])
    
    with open(output_csv, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['reference_object', 'x1', 'y1', 'z1', 'x2', 'y2', 'z2', 'notes'])
        
        # ペアにして出力
        for i in range(0, len(points) - 1, 2):
            p1 = points[i]
            p2 = points[i + 1]
            writer.writerow([
                reference_object,
                p1[0], p1[1], p1[2],
                p2[0], p2[1], p2[2],
                f'MeshLab測定ペア{i//2 + 1}'
            ])

# 使用例
convert_pp_to_csv('scale_bar.pp', 'standard_scale_bar_100mm', 'measurements.csv')
```

---

## Geomagic Design X

### 測定点の取得方法

#### 1. 測定機能の使用
1. スキャンデータをインポート
2. **Measure** タブ → **Distance** ツール
3. 基準オブジェクトの両端をクリック
4. 測定結果が表示される

#### 2. 座標のエクスポート
1. **Measure** → **Export Measurements**
2. `.txt` または `.csv` 形式で保存

#### 3. Geomagicエクスポート形式（例）
```
Measurement 1
Type: Distance
Point 1: (150.5, 200.3, 50.0) mm
Point 2: (250.3, 200.5, 50.2) mm
Distance: 99.85 mm
```

#### 4. 自動変換スクリプト
```python
# geomagic_to_csv.py
import re
import csv

def parse_geomagic_measurements(input_file, output_csv, reference_object):
    """Geomagic測定ファイルをCSVに変換"""
    with open(input_file, 'r') as f:
        content = f.read()
    
    # 正規表現で座標を抽出
    pattern = r'Point 1: \(([^)]+)\)[^\n]*\n.*?Point 2: \(([^)]+)\)'
    matches = re.findall(pattern, content, re.DOTALL)
    
    with open(output_csv, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['reference_object', 'x1', 'y1', 'z1', 'x2', 'y2', 'z2', 'notes'])
        
        for idx, (p1_str, p2_str) in enumerate(matches, 1):
            p1 = [float(x.strip()) for x in p1_str.split(',')]
            p2 = [float(x.strip()) for x in p2_str.split(',')]
            
            writer.writerow([
                reference_object,
                p1[0], p1[1], p1[2],
                p2[0], p2[1], p2[2],
                f'Geomagic測定{idx}'
            ])

# 使用例
parse_geomagic_measurements('geomagic_export.txt', 'measurements.csv', 'calibration_cube_100mm')
```

---

## Agisoft Metashape

### 測定点の取得方法（フォトグラメトリ）

#### 1. マーカーの配置
1. 3Dモデルを生成
2. **Tools** → **Markers** → **Create Marker**
3. 基準オブジェクトの両端にマーカーを配置

#### 2. 座標のエクスポート
1. **File** → **Export** → **Export Markers**
2. XML形式で保存

#### 3. XMLファイルの例
```xml
<markers>
  <marker id="1" label="scale_start">
    <location>150.5 200.3 50.0</location>
  </marker>
  <marker id="2" label="scale_end">
    <location>250.3 200.5 50.2</location>
  </marker>
</markers>
```

#### 4. 変換スクリプト
```python
# metashape_to_csv.py
import xml.etree.ElementTree as ET
import csv

def parse_metashape_markers(xml_file, output_csv, reference_object, marker_pairs):
    """MetashapeマーカーファイルをCSVに変換
    
    Args:
        xml_file: マーカーXMLファイル
        output_csv: 出力CSVファイル
        reference_object: 基準オブジェクト名
        marker_pairs: マーカーペアのリスト [("start_label", "end_label"), ...]
    """
    tree = ET.parse(xml_file)
    root = tree.getroot()
    
    markers = {}
    for marker in root.findall('.//marker'):
        label = marker.get('label')
        location = marker.find('location').text
        coords = [float(x) for x in location.split()]
        markers[label] = coords
    
    with open(output_csv, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['reference_object', 'x1', 'y1', 'z1', 'x2', 'y2', 'z2', 'notes'])
        
        for start_label, end_label in marker_pairs:
            if start_label in markers and end_label in markers:
                p1 = markers[start_label]
                p2 = markers[end_label]
                
                writer.writerow([
                    reference_object,
                    p1[0], p1[1], p1[2],
                    p2[0], p2[1], p2[2],
                    f'{start_label} → {end_label}'
                ])

# 使用例
marker_pairs = [
    ('scale_start', 'scale_end'),
    ('cube_x_start', 'cube_x_end')
]
parse_metashape_markers('markers.xml', 'measurements.csv', 'standard_scale_bar_100mm', marker_pairs)
```

---

## RealityCapture

### 測定点の取得方法

#### 1. 制御点の使用
1. **Alignment** タブ → **Control Points**
2. 基準オブジェクト上に制御点を配置
3. **Export** → **Control Points** → `.csv`

#### 2. RealityCaptureエクスポート形式
```csv
Name,X,Y,Z,Enabled
CP_Scale_Start,150.5,200.3,50.0,1
CP_Scale_End,250.3,200.5,50.2,1
```

#### 3. 変換方法
```python
# realitycapture_to_csv.py
import csv

def convert_realitycapture_csv(input_csv, output_csv, reference_object, point_pairs):
    """RealityCapture制御点CSVを変換
    
    Args:
        input_csv: RealityCaptureエクスポートCSV
        output_csv: 出力CSV
        reference_object: 基準オブジェクト名
        point_pairs: 点名のペア [("CP_Scale_Start", "CP_Scale_End"), ...]
    """
    points = {}
    
    with open(input_csv, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            points[row['Name']] = [
                float(row['X']),
                float(row['Y']),
                float(row['Z'])
            ]
    
    with open(output_csv, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['reference_object', 'x1', 'y1', 'z1', 'x2', 'y2', 'z2', 'notes'])
        
        for p1_name, p2_name in point_pairs:
            if p1_name in points and p2_name in points:
                p1 = points[p1_name]
                p2 = points[p2_name]
                
                writer.writerow([
                    reference_object,
                    p1[0], p1[1], p1[2],
                    p2[0], p2[1], p2[2],
                    f'{p1_name} → {p2_name}'
                ])

# 使用例
point_pairs = [('CP_Scale_Start', 'CP_Scale_End')]
convert_realitycapture_csv('control_points.csv', 'measurements.csv', 'standard_scale_bar_100mm', point_pairs)
```

---

## 単位変換について

各ソフトウェアが使用する単位に注意してください：

| ソフトウェア | デフォルト単位 | ツールでの指定 |
|------------|-------------|-------------|
| CloudCompare | プロジェクト設定による | `--unit mm/cm/inch` |
| MeshLab | mm | `--unit mm` |
| Geomagic Design X | mm | `--unit mm` |
| Metashape | m（メートル） | `--unit mm` (要変換) |
| RealityCapture | mm | `--unit mm` |

### Metashapeでの単位変換例

```bash
# Metashapeはメートル単位なので、CSVの座標を1000倍する必要あり
python scale_alignment_tool.py --import-csv metashape_measurements.csv --unit mm
```

または、変換スクリプト内で対応：

```python
# メートルからミリメートルへの変換
coords_mm = [coord * 1000 for coord in coords_m]
```

---

## 統合ワークフロー例

### 完全な作業手順

#### 1. スキャン実施
```bash
# 基準オブジェクトを含めてスキャン
# スキャンソフトウェアでデータを処理
```

#### 2. 測定データの抽出
```bash
# CloudCompareで測定
# Point pickingで5箇所測定
# 座標をメモまたはエクスポート
```

#### 3. CSVファイルの作成
```csv
reference_object,x1,y1,z1,x2,y2,z2,notes
standard_scale_bar_100mm,150.5,200.3,50.0,250.3,200.5,50.2,測定1
standard_scale_bar_100mm,150.0,100.0,50.0,150.2,200.1,50.1,測定2
calibration_cube_100mm,0.0,0.0,0.0,100.05,0.1,0.0,測定3
```

#### 4. スケール調整ツールの実行
```bash
python scale_alignment_tool.py \
  --import-csv measurements.csv \
  --precision high \
  --operator "山田太郎" \
  --output report.json
```

#### 5. 結果の確認
```
============================================================
スケール調整分析結果
============================================================

補正係数: 1.001350
誤差率: ±0.270%
品質チェック: 合格 ✓
```

#### 6. スケール係数の適用
各ソフトウェアでスケール係数を適用：

**CloudCompare:**
```
Edit → Scale → 係数: 1.001350
```

**MeshLab:**
```
Filters → Normals, Curvatures and Orientation → Transform: Scale → Scale: 1.001350
```

**Geomagic:**
```
Mesh → Scale → Factor: 1.001350
```

---

## トラブルシューティング

### 座標系の不一致

**問題:** 測定値が異常に大きい/小さい

**解決策:**
1. ソフトウェアの単位設定を確認
2. `--unit` オプションで適切な単位を指定
3. 座標系の変換が必要な場合はスクリプトで対応

### 測定点の選択ミス

**問題:** 誤差が大きい（>5%）

**解決策:**
1. 基準オブジェクトの明確なエッジを選択
2. ズームして正確にクリック
3. 複数回測定して平均化

### CSVフォーマットエラー

**問題:** インポート時にエラー

**解決策:**
1. ヘッダー行が正しいか確認
2. カンマ区切りになっているか確認
3. UTF-8エンコーディングで保存

---

## 補助ツール

### 統合変換スクリプト

すべてのソフトウェアに対応した統合変換スクリプト：

```bash
# convert_to_scale_tool.py
# 使用方法:
python convert_to_scale_tool.py \
  --software cloudcompare \
  --input measurements.txt \
  --output measurements.csv \
  --reference standard_scale_bar_100mm
```

このスクリプトは別途提供されます。

---

## まとめ

このガイドに従うことで、主要な3Dスキャンソフトウェアからスケール調整ツールへのデータ移行がスムーズに行えます。

不明点がある場合は、プロジェクトのIssueトラッカーまでお問い合わせください。
