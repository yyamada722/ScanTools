#!/usr/bin/env python3
"""
スケール調整ツール (Scale Alignment Tool)

3Dスキャンデータのスケールを基準オブジェクトとの比較により校正するツール
文化財・美術品のデジタル化において正確なスケール管理を実現
"""

import json
import argparse
import sys
import csv
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum
import math


class Unit(Enum):
    """測定単位"""
    MM = "mm"
    CM = "cm"
    INCH = "inch"

    @staticmethod
    def to_mm(value: float, unit: 'Unit') -> float:
        """任意の単位をミリメートルに変換"""
        conversions = {
            Unit.MM: 1.0,
            Unit.CM: 10.0,
            Unit.INCH: 25.4
        }
        return value * conversions[unit]

    @staticmethod
    def from_mm(value: float, unit: 'Unit') -> float:
        """ミリメートルから任意の単位に変換"""
        conversions = {
            Unit.MM: 1.0,
            Unit.CM: 0.1,
            Unit.INCH: 1/25.4
        }
        return value * conversions[unit]


@dataclass
class ReferenceObject:
    """基準オブジェクト"""
    name: str
    actual_size_mm: float  # 実際のサイズ（ミリメートル）
    description: str
    certification: Optional[str] = None  # 校正証明書番号


@dataclass
class MeasurementPoint:
    """測定点"""
    x: float
    y: float
    z: float
    label: str = ""


@dataclass
class ScaleMeasurement:
    """スケール測定データ"""
    reference_object: str
    measured_size_mm: float  # スキャンデータ上での測定サイズ
    actual_size_mm: float  # 実際のサイズ
    scale_factor: float  # スケール係数
    measurement_points: List[Tuple[MeasurementPoint, MeasurementPoint]]
    timestamp: str
    operator: str
    notes: str = ""


@dataclass
class AlignmentResult:
    """スケール調整結果"""
    original_scale_factor: float
    corrected_scale_factor: float
    error_percentage: float
    measurements: List[ScaleMeasurement]
    recommendation: str
    quality_check_passed: bool


class ScaleAlignmentTool:
    """スケール調整ツールのメインクラス"""

    # 精度許容範囲の定義
    PRECISION_THRESHOLDS = {
        'high': 0.5,      # ±0.5% (高精度要求: 貴重な文化財)
        'medium': 1.0,    # ±1.0% (標準精度: 一般的な美術品)
        'low': 2.0,       # ±2.0% (低精度許容: 大型オブジェクト)
    }

    def __init__(self, config_path: Optional[Path] = None):
        """
        初期化

        Args:
            config_path: 設定ファイルのパス
        """
        self.reference_objects: Dict[str, ReferenceObject] = {}
        self.measurements: List[ScaleMeasurement] = []

        if config_path and config_path.exists():
            self.load_config(config_path)
        else:
            self._load_default_references()

    def _load_default_references(self):
        """デフォルト基準オブジェクトを読み込む"""
        defaults = [
            ReferenceObject(
                name="standard_scale_bar_100mm",
                actual_size_mm=100.0,
                description="標準スケールバー 100mm（ISO認証）",
                certification="ISO-CAL-2024-001"
            ),
            ReferenceObject(
                name="standard_scale_bar_50mm",
                actual_size_mm=50.0,
                description="標準スケールバー 50mm（ISO認証）",
                certification="ISO-CAL-2024-002"
            ),
            ReferenceObject(
                name="calibration_cube_100mm",
                actual_size_mm=100.0,
                description="校正用キューブ 100mm×100mm×100mm",
                certification="ISO-CAL-2024-003"
            ),
            ReferenceObject(
                name="custom_reference",
                actual_size_mm=0.0,
                description="カスタム基準オブジェクト（サイズ要設定）"
            ),
        ]

        for ref in defaults:
            self.reference_objects[ref.name] = ref

    def load_config(self, config_path: Path):
        """
        設定ファイルから基準オブジェクトを読み込む

        Args:
            config_path: JSON設定ファイルのパス
        """
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)

            for ref_data in config.get('reference_objects', []):
                ref = ReferenceObject(**ref_data)
                self.reference_objects[ref.name] = ref

            print(f"✓ 設定ファイル読み込み完了: {len(self.reference_objects)}個の基準オブジェクト")

        except Exception as e:
            print(f"✗ 設定ファイル読み込みエラー: {e}", file=sys.stderr)
            self._load_default_references()

    def save_config(self, config_path: Path):
        """
        基準オブジェクトを設定ファイルに保存

        Args:
            config_path: JSON設定ファイルのパス
        """
        config = {
            'reference_objects': [asdict(ref) for ref in self.reference_objects.values()],
            'created': datetime.now().isoformat()
        }

        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)

        print(f"✓ 設定ファイル保存完了: {config_path}")

    def calculate_distance(self, p1: MeasurementPoint, p2: MeasurementPoint) -> float:
        """
        2点間の3D距離を計算

        Args:
            p1: 測定点1
            p2: 測定点2

        Returns:
            距離（ミリメートル）
        """
        dx = p2.x - p1.x
        dy = p2.y - p1.y
        dz = p2.z - p1.z
        return math.sqrt(dx*dx + dy*dy + dz*dz)

    def add_measurement(
        self,
        reference_name: str,
        point_pairs: List[Tuple[MeasurementPoint, MeasurementPoint]],
        operator: str,
        notes: str = ""
    ) -> ScaleMeasurement:
        """
        スケール測定を追加

        Args:
            reference_name: 基準オブジェクト名
            point_pairs: 測定点のペアのリスト
            operator: 測定者名
            notes: 備考

        Returns:
            測定データ

        Raises:
            ValueError: 基準オブジェクトが見つからない、または測定データが不正
        """
        # バリデーション
        if not reference_name:
            raise ValueError("基準オブジェクト名が指定されていません")

        if reference_name not in self.reference_objects:
            available = ", ".join(self.reference_objects.keys())
            raise ValueError(
                f"基準オブジェクト '{reference_name}' が見つかりません。\n"
                f"利用可能: {available}"
            )

        if not point_pairs:
            raise ValueError("測定点のペアが指定されていません")

        if not operator:
            raise ValueError("測定者名が指定されていません")

        ref_obj = self.reference_objects[reference_name]

        if ref_obj.actual_size_mm <= 0:
            raise ValueError(
                f"基準オブジェクト '{reference_name}' の実際のサイズが不正です: "
                f"{ref_obj.actual_size_mm}mm"
            )

        # 複数の測定点ペアから平均距離を計算
        distances = [self.calculate_distance(p1, p2) for p1, p2 in point_pairs]

        # 異常値チェック
        if any(d <= 0 for d in distances):
            raise ValueError("測定距離が0以下の値を含んでいます。測定点を確認してください")

        measured_size = sum(distances) / len(distances)

        # スケール係数を計算（ゼロ除算対策）
        if measured_size <= 0:
            raise ValueError(f"測定サイズが不正です: {measured_size}mm")

        scale_factor = ref_obj.actual_size_mm / measured_size

        measurement = ScaleMeasurement(
            reference_object=reference_name,
            measured_size_mm=measured_size,
            actual_size_mm=ref_obj.actual_size_mm,
            scale_factor=scale_factor,
            measurement_points=point_pairs,
            timestamp=datetime.now().isoformat(),
            operator=operator,
            notes=notes
        )

        self.measurements.append(measurement)
        return measurement

    def analyze_alignment(
        self,
        precision_level: str = 'medium'
    ) -> AlignmentResult:
        """
        スケール調整を分析して結果を返す

        Args:
            precision_level: 精度レベル ('high', 'medium', 'low')

        Returns:
            調整結果
        """
        if not self.measurements:
            raise ValueError("測定データがありません")

        # スケール係数の統計計算
        scale_factors = [m.scale_factor for m in self.measurements]
        avg_scale = sum(scale_factors) / len(scale_factors)

        # 誤差率の計算
        errors = [abs(sf - avg_scale) / avg_scale * 100 for sf in scale_factors]
        max_error = max(errors)
        avg_error = sum(errors) / len(errors)

        # 精度閾値の取得
        threshold = self.PRECISION_THRESHOLDS.get(precision_level, 1.0)
        quality_check_passed = max_error <= threshold

        # 推奨事項の生成
        recommendation = self._generate_recommendation(
            avg_scale, max_error, avg_error, threshold, quality_check_passed
        )

        result = AlignmentResult(
            original_scale_factor=1.0,
            corrected_scale_factor=avg_scale,
            error_percentage=max_error,
            measurements=self.measurements,
            recommendation=recommendation,
            quality_check_passed=quality_check_passed
        )

        return result

    def _generate_recommendation(
        self,
        avg_scale: float,
        max_error: float,
        avg_error: float,
        threshold: float,
        passed: bool
    ) -> str:
        """推奨事項を生成"""
        recommendations = []

        if passed:
            recommendations.append(f"✓ スケール調整が精度基準（±{threshold}%）を満たしています")
            recommendations.append(f"  補正係数: {avg_scale:.6f}")
            recommendations.append(f"  最大誤差: ±{max_error:.3f}%")
        else:
            recommendations.append(f"✗ スケール調整が精度基準（±{threshold}%）を超えています")
            recommendations.append(f"  最大誤差: ±{max_error:.3f}% > 基準 ±{threshold}%")
            recommendations.append("")
            recommendations.append("【推奨対応】")

            if max_error > 5.0:
                recommendations.append("• 機器の再校正を実施してください")
                recommendations.append("• スキャン条件（距離、角度）を確認してください")
            elif max_error > 2.0:
                recommendations.append("• 基準オブジェクトの配置位置を見直してください")
                recommendations.append("• 追加の測定点を取得してください")
            else:
                recommendations.append("• 測定点の選定を見直してください")

        recommendations.append("")
        recommendations.append(f"平均誤差: ±{avg_error:.3f}%")
        recommendations.append(f"測定回数: {len(self.measurements)}回")

        return "\n".join(recommendations)

    def export_report(self, output_path: Path, result: AlignmentResult):
        """
        分析結果をレポートとして出力

        Args:
            output_path: 出力ファイルパス
            result: 調整結果
        """
        report = {
            'report_info': {
                'created': datetime.now().isoformat(),
                'tool_version': '1.0.0',
                'measurement_count': len(result.measurements)
            },
            'alignment_result': {
                'original_scale_factor': result.original_scale_factor,
                'corrected_scale_factor': result.corrected_scale_factor,
                'error_percentage': result.error_percentage,
                'quality_check_passed': result.quality_check_passed,
                'recommendation': result.recommendation
            },
            'measurements': [
                {
                    'reference_object': m.reference_object,
                    'measured_size_mm': m.measured_size_mm,
                    'actual_size_mm': m.actual_size_mm,
                    'scale_factor': m.scale_factor,
                    'timestamp': m.timestamp,
                    'operator': m.operator,
                    'notes': m.notes,
                    'point_count': len(m.measurement_points)
                }
                for m in result.measurements
            ]
        }

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

        print(f"\n✓ レポート出力完了: {output_path}")

    def import_measurements_from_csv(
        self,
        csv_path: Path,
        operator: str = "CSV Import",
        unit: Unit = Unit.MM
    ) -> int:
        """
        CSVファイルから測定データを一括インポート

        CSVフォーマット:
        reference_object,x1,y1,z1,x2,y2,z2,notes

        Args:
            csv_path: CSVファイルのパス
            operator: 測定者名（デフォルト値）
            unit: 座標の単位

        Returns:
            インポートした測定数

        Raises:
            FileNotFoundError: ファイルが見つからない
            ValueError: CSVフォーマットが不正
        """
        if not csv_path.exists():
            raise FileNotFoundError(f"CSVファイルが見つかりません: {csv_path}")

        imported_count = 0
        errors = []

        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)

            required_fields = ['reference_object', 'x1', 'y1', 'z1', 'x2', 'y2', 'z2']

            for row_num, row in enumerate(reader, start=2):  # start=2 (ヘッダー行の次)
                try:
                    # 必須フィールドチェック
                    missing_fields = [f for f in required_fields if f not in row or not row[f]]
                    if missing_fields:
                        raise ValueError(f"必須フィールドが不足: {', '.join(missing_fields)}")

                    # 座標を読み込み（単位変換）
                    x1 = Unit.to_mm(float(row['x1']), unit)
                    y1 = Unit.to_mm(float(row['y1']), unit)
                    z1 = Unit.to_mm(float(row['z1']), unit)
                    x2 = Unit.to_mm(float(row['x2']), unit)
                    y2 = Unit.to_mm(float(row['y2']), unit)
                    z2 = Unit.to_mm(float(row['z2']), unit)

                    p1 = MeasurementPoint(x1, y1, z1, label=f"row{row_num}_p1")
                    p2 = MeasurementPoint(x2, y2, z2, label=f"row{row_num}_p2")

                    notes = row.get('notes', '')

                    # 測定を追加
                    self.add_measurement(
                        reference_name=row['reference_object'],
                        point_pairs=[(p1, p2)],
                        operator=operator,
                        notes=notes
                    )

                    imported_count += 1

                except Exception as e:
                    errors.append(f"行{row_num}: {e}")

        if errors:
            print(f"\n⚠ インポート中にエラーが発生しました:", file=sys.stderr)
            for error in errors[:10]:  # 最初の10個まで表示
                print(f"  {error}", file=sys.stderr)
            if len(errors) > 10:
                print(f"  ... 他 {len(errors) - 10} 件のエラー", file=sys.stderr)

        print(f"✓ CSV インポート完了: {imported_count}件の測定を追加")
        return imported_count

    def export_measurements_to_csv(
        self,
        csv_path: Path,
        unit: Unit = Unit.MM
    ):
        """
        測定データをCSVファイルにエクスポート

        Args:
            csv_path: 出力CSVファイルのパス
            unit: 出力する座標の単位
        """
        with open(csv_path, 'w', encoding='utf-8', newline='') as f:
            fieldnames = [
                'reference_object', 'x1', 'y1', 'z1', 'x2', 'y2', 'z2',
                'measured_size_mm', 'actual_size_mm', 'scale_factor',
                'timestamp', 'operator', 'notes'
            ]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()

            for m in self.measurements:
                for p1, p2 in m.measurement_points:
                    writer.writerow({
                        'reference_object': m.reference_object,
                        'x1': Unit.from_mm(p1.x, unit),
                        'y1': Unit.from_mm(p1.y, unit),
                        'z1': Unit.from_mm(p1.z, unit),
                        'x2': Unit.from_mm(p2.x, unit),
                        'y2': Unit.from_mm(p2.y, unit),
                        'z2': Unit.from_mm(p2.z, unit),
                        'measured_size_mm': m.measured_size_mm,
                        'actual_size_mm': m.actual_size_mm,
                        'scale_factor': m.scale_factor,
                        'timestamp': m.timestamp,
                        'operator': m.operator,
                        'notes': m.notes
                    })

        print(f"✓ CSV エクスポート完了: {csv_path}")

    def print_summary(self, result: AlignmentResult):
        """結果のサマリーを表示"""
        print("\n" + "="*60)
        print("スケール調整分析結果")
        print("="*60)
        print(f"\n補正係数: {result.corrected_scale_factor:.6f}")
        print(f"誤差率: ±{result.error_percentage:.3f}%")
        print(f"品質チェック: {'合格 ✓' if result.quality_check_passed else '要対応 ✗'}")
        print(f"\n{result.recommendation}")
        print("\n" + "="*60)


def main():
    """メインエントリーポイント"""
    parser = argparse.ArgumentParser(
        description='3Dスキャンデータのスケール調整ツール',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用例:
  # 設定ファイルを作成
  python scale_alignment_tool.py --init-config config.json

  # 対話モードで測定
  python scale_alignment_tool.py --interactive

  # レポート出力
  python scale_alignment_tool.py --config config.json --output report.json
        """
    )

    parser.add_argument(
        '--config', '-c',
        type=Path,
        help='設定ファイルのパス'
    )

    parser.add_argument(
        '--init-config',
        type=Path,
        help='デフォルト設定ファイルを作成'
    )

    parser.add_argument(
        '--interactive', '-i',
        action='store_true',
        help='対話モードで実行'
    )

    parser.add_argument(
        '--precision',
        choices=['high', 'medium', 'low'],
        default='medium',
        help='精度レベル (default: medium)'
    )

    parser.add_argument(
        '--output', '-o',
        type=Path,
        help='レポート出力先'
    )

    parser.add_argument(
        '--import-csv',
        type=Path,
        help='CSVファイルから測定データをインポート'
    )

    parser.add_argument(
        '--export-csv',
        type=Path,
        help='測定データをCSVファイルにエクスポート'
    )

    parser.add_argument(
        '--unit',
        choices=['mm', 'cm', 'inch'],
        default='mm',
        help='CSVインポート/エクスポート時の単位 (default: mm)'
    )

    parser.add_argument(
        '--operator',
        type=str,
        default='Unknown',
        help='測定者名（CSVインポート時のデフォルト値）'
    )

    args = parser.parse_args()

    # 設定ファイル初期化
    if args.init_config:
        tool = ScaleAlignmentTool()
        tool.save_config(args.init_config)
        return

    # ツール初期化
    tool = ScaleAlignmentTool(args.config)

    # 単位の変換
    unit_map = {
        'mm': Unit.MM,
        'cm': Unit.CM,
        'inch': Unit.INCH
    }
    unit = unit_map[args.unit]

    # CSVインポート
    if args.import_csv:
        try:
            tool.import_measurements_from_csv(args.import_csv, args.operator, unit)
        except Exception as e:
            print(f"✗ CSVインポートエラー: {e}", file=sys.stderr)
            return

    # 対話モード
    if args.interactive:
        run_interactive_mode(tool, args.precision)

    # 測定データがあれば分析
    if tool.measurements:
        result = tool.analyze_alignment(args.precision)
        tool.print_summary(result)

        if args.output:
            tool.export_report(args.output, result)

        # CSVエクスポート
        if args.export_csv:
            tool.export_measurements_to_csv(args.export_csv, unit)
    elif not args.import_csv and not args.interactive:
        print("測定データがありません。--interactive または --import-csv を使用してください。")
        return


def run_interactive_mode(tool: ScaleAlignmentTool, precision: str):
    """対話モードで測定を実施"""
    print("\n" + "="*60)
    print("スケール調整ツール - 対話モード")
    print("="*60)

    # 基準オブジェクトの選択
    print("\n利用可能な基準オブジェクト:")
    for i, (name, ref) in enumerate(tool.reference_objects.items(), 1):
        print(f"{i}. {name}: {ref.actual_size_mm}mm - {ref.description}")

    ref_idx = int(input("\n基準オブジェクトを選択 (番号): ")) - 1
    ref_name = list(tool.reference_objects.keys())[ref_idx]

    # 測定者名
    operator = input("測定者名: ")

    # 測定点の入力
    print("\n測定点を入力してください（2点で1組）")
    point_pairs = []

    while True:
        try:
            print(f"\n測定ペア {len(point_pairs) + 1}:")

            print("  点1:")
            x1 = float(input("    X座標: "))
            y1 = float(input("    Y座標: "))
            z1 = float(input("    Z座標: "))
            p1 = MeasurementPoint(x1, y1, z1, label="start")

            print("  点2:")
            x2 = float(input("    X座標: "))
            y2 = float(input("    Y座標: "))
            z2 = float(input("    Z座標: "))
            p2 = MeasurementPoint(x2, y2, z2, label="end")

            point_pairs.append((p1, p2))

            distance = tool.calculate_distance(p1, p2)
            print(f"  → 測定距離: {distance:.3f}mm")

            more = input("\n追加の測定ペアを入力しますか？ (y/n): ")
            if more.lower() != 'y':
                break

        except ValueError as e:
            print(f"入力エラー: {e}")
            continue

    # 備考
    notes = input("\n備考（任意）: ")

    # 測定を追加
    measurement = tool.add_measurement(ref_name, point_pairs, operator, notes)
    print(f"\n✓ 測定を追加しました（スケール係数: {measurement.scale_factor:.6f}）")

    # さらに測定を追加するか確認
    another = input("\n別の測定を追加しますか？ (y/n): ")
    if another.lower() == 'y':
        run_interactive_mode(tool, precision)


if __name__ == '__main__':
    main()
