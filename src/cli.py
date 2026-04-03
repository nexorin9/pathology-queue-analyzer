"""
命令行工具

使用 argparse 实现命令行工具，支持参数：
--days（模拟天数）、--specimens（标本数）、--output（输出目录）、--format（输出格式）
"""

import argparse
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.simulator.config import SimulatorConfig
from src.simulator.simulator import SpecimenSimulator
from src.reporter.report_generator import ReportGenerator


def create_parser() -> argparse.ArgumentParser:
    """创建命令行参数解析器"""
    parser = argparse.ArgumentParser(
        description="病理标本流转排队论分析工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python src/cli.py --days 7 --specimens 100
  python src/cli.py --days 3 --specimens 50 --output ./output
  python src/cli.py --days 1 --format console
  python src/cli.py --help
        """,
    )

    parser.add_argument(
        "--days",
        type=int,
        default=7,
        help="模拟天数（默认: 7）",
    )

    parser.add_argument(
        "--specimens",
        type=int,
        default=50,
        help="每天平均标本数量（默认: 50）",
    )

    parser.add_argument(
        "--output",
        type=str,
        default="data",
        help="输出目录（默认: data）",
    )

    parser.add_argument(
        "--format",
        type=str,
        nargs="+",
        default=["console", "png", "html"],
        choices=["console", "png", "html", "csv", "all"],
        help="输出格式（默认: console png html）",
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="随机种子（默认: None，使用系统时间）",
    )

    parser.add_argument(
        "--enable-delay",
        action="store_true",
        help="启用延迟注入（模拟异常情况）",
    )

    parser.add_argument(
        "--save-json",
        action="store_true",
        help="保存模拟结果 JSON 文件",
    )

    return parser


def main():
    """主函数"""
    parser = create_parser()
    args = parser.parse_args()

    # 处理 "all" 格式
    formats = args.format
    if "all" in formats:
        formats = ["console", "png", "html", "csv"]

    print("=" * 60)
    print("病理标本流转排队论分析工具")
    print("=" * 60)
    print()

    # 1. 创建配置
    print(f"[1/4] 创建模拟配置...")
    print(f"  - 模拟天数: {args.days}")
    print(f"  - 每天标本数: {args.specimens}")
    print(f"  - 输出目录: {args.output}")
    print(f"  - 输出格式: {', '.join(formats)}")
    print(f"  - 随机种子: {args.seed or '系统时间'}")
    print(f"  - 延迟注入: {'启用' if args.enable_delay else '禁用'}")

    config = SimulatorConfig(
        simulation_days=args.days,
        specimens_per_day=args.specimens,
        random_seed=args.seed,
        enable_delay_injection=args.enable_delay,
        output_dir=args.output,
    )

    # 2. 运行模拟
    print(f"\n[2/4] 运行模拟...")
    simulator = SpecimenSimulator(config)
    specimens = simulator.run()
    print(f"  - 生成标本数: {len(specimens)}")

    # 3. 保存 JSON
    if args.save_json:
        print(f"\n[3/4] 保存模拟结果...")
        json_path = os.path.join(args.output, "simulation_output.json")
        os.makedirs(args.output, exist_ok=True)
        simulator.save_to_file(json_path)
        print(f"  - 已保存到: {json_path}")

    # 4. 生成报告
    print(f"\n[4/4] 生成报告...")
    report_gen = ReportGenerator(specimens, output_dir=args.output)
    results = report_gen.generate_all(formats=formats)

    print()
    print("=" * 60)
    print("报告生成完成！")
    print("=" * 60)

    # 显示输出文件
    if "png" in formats and "png" in results:
        print("\nPNG 图表:")
        for name, path in results["png"].items():
            print(f"  - {name}: {path}")

    if "html" in formats and "html" in results:
        print(f"\nHTML 报告: {results['html']}")

    if "csv" in formats and "csv" in results:
        print("\nCSV 数据:")
        for name, path in results["csv"].items():
            print(f"  - {name}: {path}")

    print()


if __name__ == "__main__":
    main()
