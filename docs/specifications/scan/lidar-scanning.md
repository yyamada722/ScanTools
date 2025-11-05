# LiDARスキャン仕様書

## 概要

LiDAR（Light Detection and Ranging）スキャンモジュールは、レーザー測距技術を用いて高精度な3Dポイントクラウドを生成する機能を提供します。

## 目的

- レーザー測距による高精度3Dデータ取得
- リアルタイムポイントクラウド生成
- 長距離・広範囲スキャンのサポート
- 高速データ取得と処理

## スコープ

### 対象範囲
- ToF (Time of Flight) 方式のLiDARセンサーサポート
- 固定式・回転式LiDARのサポート
- リアルタイム・バッチ処理モード
- 屋内・屋外スキャン対応

### 対象外
- イメージングLiDAR（別モジュールで対応）
- 航空LiDAR（将来拡張予定）

## 機能要件

### 1. デバイスサポート

#### サポート対象LiDARタイプ
- **2D LiDAR**: 単一平面スキャン
- **3D LiDAR**: 多層スキャン（Velodyne、Ouster等）
- **Solid-state LiDAR**: 可動部なしタイプ
- **汎用センサー**: カスタムプロトコル対応

#### インターフェース
- USB接続
- Ethernet（UDP/TCP）
- シリアル通信（RS-232/RS-485）

### 2. データ取得

#### 測定パラメータ
```python
class LidarScanParameters:
    """LiDARスキャンパラメータ"""

    # 基本パラメータ
    scan_mode: str              # 'single', 'continuous', 'triggered'
    scan_rate: float            # スキャン周波数 (Hz)
    angular_resolution: float   # 角度分解能 (度)
    range_min: float            # 最小測距距離 (m)
    range_max: float            # 最大測距距離 (m)

    # 回転スキャン
    horizontal_fov: tuple       # 水平視野角 (開始角, 終了角)
    vertical_fov: tuple         # 垂直視野角 (開始角, 終了角)
    rotation_speed: float       # 回転速度 (rpm)

    # フィルタリング
    intensity_threshold: float  # 強度閾値
    distance_filter: bool       # 距離フィルタ有効化
    outlier_removal: bool       # 外れ値除去
```

#### データ形式
```python
class LidarPoint:
    """LiDAR測定点"""
    x: float                    # X座標 (m)
    y: float                    # Y座標 (m)
    z: float                    # Z座標 (m)
    intensity: float            # 反射強度 (0-255 or 0-65535)
    timestamp: float            # タイムスタンプ (秒)
    ring: int                   # リング番号（多層LiDAR）
    range: float                # 距離 (m)
    azimuth: float              # 方位角 (度)
    elevation: float            # 仰角 (度)
```

### 3. ポイントクラウド生成

#### 座標変換
- 球面座標 → 直交座標変換
- センサー座標系 → ワールド座標系変換
- 外部パラメータ（位置・姿勢）の適用

#### データ処理パイプライン
```
LiDAR生データ → 座標変換 → フィルタリング → キャリブレーション適用 → ポイントクラウド
```

### 4. リアルタイム処理

#### ストリーミングモード
- データ取得と処理の並列化
- バッファ管理（リングバッファ）
- フレームレート制御
- 遅延最小化

#### 可視化
- リアルタイムポイントクラウド表示
- 更新頻度: 10-30 FPS
- カラーマッピング（距離、強度、高さ等）

### 5. データ保存

#### ファイル形式
- **PLY**: ポイントクラウド標準形式
- **PCD**: PCL形式
- **LAS/LAZ**: 測量用形式（大規模データ）
- **BAG**: ROSバッグ形式（ロボティクス用）
- **カスタム形式**: 独自バイナリ形式（高速I/O）

#### メタデータ
```json
{
  "scan_info": {
    "device": "Velodyne VLP-16",
    "timestamp": "2025-11-05T10:30:00Z",
    "duration": 60.5,
    "num_points": 1500000
  },
  "parameters": {
    "scan_rate": 10.0,
    "range_max": 100.0,
    "angular_resolution": 0.2
  },
  "coordinate_system": {
    "type": "right-handed",
    "units": "meters",
    "reference_frame": "world"
  }
}
```

## 非機能要件

### パフォーマンス
- 最小スキャンレート: 1 Hz
- 最大スキャンレート: 100 Hz
- 最大処理点数: 300,000 points/sec
- リアルタイム処理遅延: < 100ms

### 精度
- 距離精度: ±3cm @ 10m（一般的な仕様）
- 角度精度: ±0.1°
- 時刻同期精度: ±1ms

### 信頼性
- デバイス切断時の自動再接続
- データ損失検出とログ記録
- エラー時の部分データ保存

## インターフェース仕様

### API設計

#### 基本的な使用例
```python
from scantools.lidar import LidarScanner, LidarScanParameters

# スキャナーの初期化
scanner = LidarScanner(device="/dev/ttyUSB0", device_type="velodyne_vlp16")

# パラメータ設定
params = LidarScanParameters(
    scan_mode="continuous",
    scan_rate=10.0,
    range_min=0.5,
    range_max=100.0,
    outlier_removal=True
)

# スキャン開始
scanner.start(params)

# データ取得（コールバック方式）
def on_pointcloud(cloud):
    print(f"Received {len(cloud)} points")
    # 処理...

scanner.register_callback(on_pointcloud)

# または、イテレータ方式
for cloud in scanner.stream():
    print(f"Frame: {len(cloud)} points")
    # 処理...

# 停止と保存
scanner.stop()
scanner.save("output.ply")
```

#### クラス構造
```python
class LidarScanner:
    """LiDARスキャナーのメインクラス"""

    def __init__(self, device: str, device_type: str, **kwargs):
        """初期化"""
        pass

    def start(self, params: LidarScanParameters) -> bool:
        """スキャン開始"""
        pass

    def stop(self) -> None:
        """スキャン停止"""
        pass

    def pause(self) -> None:
        """スキャン一時停止"""
        pass

    def resume(self) -> None:
        """スキャン再開"""
        pass

    def get_frame(self) -> PointCloud:
        """1フレーム取得（ブロッキング）"""
        pass

    def stream(self) -> Iterator[PointCloud]:
        """ストリーミング取得"""
        pass

    def register_callback(self, callback: Callable) -> None:
        """コールバック登録"""
        pass

    def save(self, filepath: str, format: str = "ply") -> None:
        """データ保存"""
        pass

    def get_status(self) -> Dict:
        """ステータス取得"""
        pass
```

### デバイスドライバ

#### ドライバインターフェース
```python
class LidarDriver(ABC):
    """LiDARドライバの基底クラス"""

    @abstractmethod
    def connect(self) -> bool:
        """デバイス接続"""
        pass

    @abstractmethod
    def disconnect(self) -> None:
        """デバイス切断"""
        pass

    @abstractmethod
    def read_frame(self) -> RawLidarData:
        """生データ読み込み"""
        pass

    @abstractmethod
    def configure(self, params: Dict) -> bool:
        """デバイス設定"""
        pass
```

## データフロー

### スキャンフロー
```
[LiDARデバイス]
      ↓
[ドライバ] ← デバイス固有プロトコル
      ↓
[生データパーサー] ← バイナリデータ → 構造化データ
      ↓
[座標変換] ← 球面座標 → 直交座標
      ↓
[フィルタリング] ← ノイズ除去、距離フィルタ
      ↓
[キャリブレーション適用] ← 外部パラメータ、歪み補正
      ↓
[ポイントクラウド生成]
      ↓
[出力] → ファイル / ストリーム / 可視化
```

## エラーハンドリング

### エラー種別
1. **デバイスエラー**
   - 接続失敗
   - タイムアウト
   - 通信エラー

2. **データエラー**
   - 不正なデータフォーマット
   - チェックサムエラー
   - データ欠損

3. **処理エラー**
   - メモリ不足
   - 処理遅延（バッファオーバーフロー）

### エラー処理方針
- 再試行可能なエラーは自動リトライ（最大3回）
- 致命的エラーは例外をスロー
- 全エラーをログに記録
- ユーザーへのエラー通知（コールバック）

## テスト要件

### 単体テスト
- 座標変換の正確性
- フィルタリングアルゴリズム
- データパーサー

### 統合テスト
- 実デバイスとの接続
- 長時間稼働テスト
- エラーハンドリング

### パフォーマンステスト
- 処理速度ベンチマーク
- メモリ使用量
- CPU使用率

## セキュリティ考慮事項

- デバイスアクセス権限の確認
- ネットワーク通信の暗号化（Ethernet接続時）
- 保存データの暗号化オプション

## 将来拡張

- 複数LiDARの同期スキャン
- LiDAR-カメラフュージョン
- SLAMとの統合
- 航空LiDARサポート
- GPSとの統合

## 参照

### 関連ドキュメント
- [3Dスキャン仕様書概要](./overview.md)
- [ポイントクラウド処理仕様](./pointcloud-processing.md)
- [キャリブレーション仕様](./calibration.md)

### 外部リソース
- [ROS sensor_msgs/PointCloud2](http://docs.ros.org/en/api/sensor_msgs/html/msg/PointCloud2.html)
- [PCL Documentation](https://pointclouds.org/)
- [LAS Specification](https://www.asprs.org/divisions-committees/lidar-division/laser-las-file-format-exchange-activities)

## バージョン履歴

| バージョン | 日付 | 変更内容 |
|-----------|------|---------|
| 1.0.0 | 2025-11-05 | 初版作成 |
