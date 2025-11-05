#!/usr/bin/env python3
"""
スケール調整ツールのテストスクリプト

使用方法:
  python test_scale_alignment.py
"""

from scale_alignment_tool import (
    ScaleAlignmentTool,
    MeasurementPoint,
    ReferenceObject
)
from pathlib import Path


def test_basic_measurement():
    """基本的な測定のテスト"""
    print("="*60)
    print("テスト: 基本的なスケール測定")
    print("="*60)

    # ツールの初期化
    tool = ScaleAlignmentTool()

    # 測定データの追加（100mmスケールバーを99.85mmで測定）
    point_pairs = [
        (
            MeasurementPoint(150.5, 200.3, 50.0, "start_1"),
            MeasurementPoint(250.3, 200.5, 50.2, "end_1")
        )
    ]

    measurement = tool.add_measurement(
        reference_name="standard_scale_bar_100mm",
        point_pairs=point_pairs,
        operator="テストユーザー",
        notes="自動テスト実行"
    )

    print(f"\n測定結果:")
    print(f"  基準オブジェクト: {measurement.reference_object}")
    print(f"  実際のサイズ: {measurement.actual_size_mm}mm")
    print(f"  測定サイズ: {measurement.measured_size_mm:.3f}mm")
    print(f"  スケール係数: {measurement.scale_factor:.6f}")

    return tool


def test_multiple_measurements():
    """複数測定のテスト"""
    print("\n" + "="*60)
    print("テスト: 複数測定による精度向上")
    print("="*60)

    tool = ScaleAlignmentTool()

    # 測定1: 100mmスケールバー（水平配置）
    tool.add_measurement(
        reference_name="standard_scale_bar_100mm",
        point_pairs=[(
            MeasurementPoint(150.5, 200.3, 50.0),
            MeasurementPoint(250.3, 200.5, 50.2)
        )],
        operator="山田太郎",
        notes="水平配置"
    )

    # 測定2: 100mmスケールバー（垂直配置）
    tool.add_measurement(
        reference_name="standard_scale_bar_100mm",
        point_pairs=[(
            MeasurementPoint(150.0, 100.0, 50.0),
            MeasurementPoint(150.2, 200.1, 50.1)
        )],
        operator="山田太郎",
        notes="垂直配置"
    )

    # 測定3: 校正キューブ
    tool.add_measurement(
        reference_name="calibration_cube_100mm",
        point_pairs=[(
            MeasurementPoint(0.0, 0.0, 0.0),
            MeasurementPoint(100.05, 0.1, 0.0)
        )],
        operator="山田太郎",
        notes="キューブX軸"
    )

    print(f"\n測定数: {len(tool.measurements)}")
    for i, m in enumerate(tool.measurements, 1):
        print(f"\n測定{i}:")
        print(f"  基準: {m.reference_object}")
        print(f"  測定サイズ: {m.measured_size_mm:.3f}mm")
        print(f"  スケール係数: {m.scale_factor:.6f}")
        print(f"  備考: {m.notes}")

    return tool


def test_precision_levels():
    """異なる精度レベルでのテスト"""
    print("\n" + "="*60)
    print("テスト: 精度レベル別の分析")
    print("="*60)

    # 測定データを準備
    tool = test_multiple_measurements()

    # 各精度レベルでの分析
    for precision in ['high', 'medium', 'low']:
        print(f"\n{'='*60}")
        print(f"精度レベル: {precision.upper()}")
        print(f"{'='*60}")

        result = tool.analyze_alignment(precision)
        tool.print_summary(result)


def test_config_save_load():
    """設定ファイルの保存・読み込みテスト"""
    print("\n" + "="*60)
    print("テスト: 設定ファイルの保存と読み込み")
    print("="*60)

    # カスタム基準オブジェクトを作成
    tool = ScaleAlignmentTool()

    custom_ref = ReferenceObject(
        name="test_custom_bar",
        actual_size_mm=150.0,
        description="テスト用カスタムバー 150mm",
        certification="TEST-2025-001"
    )
    tool.reference_objects[custom_ref.name] = custom_ref

    # 保存
    config_path = Path("test_config.json")
    tool.save_config(config_path)

    # 読み込み
    tool2 = ScaleAlignmentTool(config_path)

    print(f"\n読み込んだ基準オブジェクト:")
    for name, ref in tool2.reference_objects.items():
        print(f"  - {name}: {ref.actual_size_mm}mm")

    # クリーンアップ
    if config_path.exists():
        config_path.unlink()
        print(f"\n✓ テストファイル削除: {config_path}")


def test_report_generation():
    """レポート生成のテスト"""
    print("\n" + "="*60)
    print("テスト: レポート生成")
    print("="*60)

    # 測定データを準備
    tool = test_multiple_measurements()

    # 分析実行
    result = tool.analyze_alignment('high')

    # レポート出力
    report_path = Path("test_report.json")
    tool.export_report(report_path, result)

    print(f"\nレポートサイズ: {report_path.stat().st_size} bytes")

    # クリーンアップ
    if report_path.exists():
        report_path.unlink()
        print(f"✓ テストファイル削除: {report_path}")


def main():
    """全テストを実行"""
    print("\n" + "="*70)
    print("スケール調整ツール - 自動テスト実行")
    print("="*70)

    try:
        # 基本測定テスト
        test_basic_measurement()

        # 複数測定テスト
        test_multiple_measurements()

        # 精度レベルテスト
        test_precision_levels()

        # 設定ファイルテスト
        test_config_save_load()

        # レポート生成テスト
        test_report_generation()

        print("\n" + "="*70)
        print("✓ 全テスト完了")
        print("="*70)

    except Exception as e:
        print(f"\n✗ テスト失敗: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0


if __name__ == '__main__':
    exit(main())
