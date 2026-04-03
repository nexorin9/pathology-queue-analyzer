"""
病理标本流转排队论分析工具 - 主入口

整合模拟器→分析器→报告生成器的完整流程
"""

import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.simulator.config import SimulatorConfig
from src.simulator.simulator import SpecimenSimulator
from src.analyzer import QueueAnalyzer
from src.reporter.report_generator import ReportGenerator


def main():
    """主函数"""
    print("=" * 60)
    print("病理标本流转排队论分析工具")
    print("=" * 60)
    print()

    # 配置
    config = SimulatorConfig(
        simulation_days=7,
        specimens_per_day=50,
        random_seed=42,
        enable_delay_injection=False,
        output_dir="data",
    )

    # 1. 模拟
    print("[1/3] 运行模拟...")
    simulator = SpecimenSimulator(config)
    specimens = simulator.run()
    print(f"  生成了 {len(specimens)} 个标本数据")

    # 2. 分析
    print("\n[2/3] 分析数据...")
    analyzer = QueueAnalyzer(specimens)
    summary = analyzer.get_summary()
    print(f"  总标本数: {summary['total_specimens']}")

    # 3. 报告
    print("\n[3/3] 生成报告...")
    report_gen = ReportGenerator(specimens, output_dir="data")
    results = report_gen.generate_all(formats=["console", "png", "html"])

    print("\n完成！")

    # 显示报告
    print("\n" + analyzer.get_full_report())

    return specimens, analyzer, results


if __name__ == "__main__":
    specimens, analyzer, results = main()
