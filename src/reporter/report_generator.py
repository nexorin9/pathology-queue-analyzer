"""
报告生成器主类

整合所有可视化输出方法，支持配置输出格式（console/png/html/csv）
"""

import os
from typing import Optional

from ..models import Specimen
from ..analyzer import QueueAnalyzer, SLADetector
from ..visualizers.gantt import plot_gantt
from ..visualizers.heatmap import plot_heatmap
from ..visualizers.bottleneck_chart import plot_bottleneck_bar
from ..visualizers.console_table import print_ledger_table, print_summary_table
from ..visualizers.html_report import generate_html_report


class ReportGenerator:
    """报告生成器"""

    def __init__(
        self,
        specimens: list[Specimen],
        output_dir: str = "data",
    ):
        """
        初始化报告生成器

        Args:
            specimens: 标本列表
            output_dir: 输出目录
        """
        self.specimens = specimens
        self.output_dir = output_dir

        # 创建输出目录
        os.makedirs(output_dir, exist_ok=True)

        # 初始化分析器
        self.analyzer = QueueAnalyzer(specimens)
        self.sla_detector = SLADetector(specimens)

    def generate_all(self, formats: Optional[list[str]] = None) -> dict:
        """
        生成所有格式的报告

        Args:
            formats: 输出格式列表，可选 ["console", "png", "html", "csv"]
                    None 则生成所有格式

        Returns:
            生成结果字典
        """
        if formats is None:
            formats = ["console", "png", "html"]

        results = {}

        # 控制台输出
        if "console" in formats:
            results["console"] = self._generate_console()

        # PNG 图表
        if "png" in formats:
            results["png"] = self._generate_png()

        # HTML 报告
        if "html" in formats:
            results["html"] = self._generate_html()

        # CSV 数据
        if "csv" in formats:
            results["csv"] = self._generate_csv()

        return results

    def _generate_console(self) -> str:
        """生成控制台报告"""
        # 打印汇总
        total = len(self.specimens)
        durations = []
        for s in self.specimens:
            if s.report_time and s.collection_time:
                durations.append((s.report_time - s.collection_time).total_seconds() / 60)

        avg_dur = sum(durations) / len(durations) if durations else 0
        max_dur = max(durations) if durations else 0

        print_summary_table(total, 0, avg_dur, max_dur)

        # 打印完整报告
        print("\n" + self.analyzer.get_full_report())

        # 打印超时台账
        violations = self.sla_detector.detect_all_violations()
        print_ledger_table(violations)

        return "console"

    def _generate_png(self) -> dict:
        """生成 PNG 图表"""
        output_files = {}

        # 甘特图
        gantt_path = os.path.join(self.output_dir, "gantt.png")
        plot_gantt(self.specimens, output_path=gantt_path)
        output_files["gantt"] = gantt_path

        # 热力图
        heatmap_path = os.path.join(self.output_dir, "heatmap.png")
        plot_heatmap(self.specimens, output_path=heatmap_path)
        output_files["heatmap"] = heatmap_path

        # 瓶颈柱状图
        bottleneck_path = os.path.join(self.output_dir, "bottleneck.png")
        plot_bottleneck_bar(self.analyzer.node_stats, output_path=bottleneck_path)
        output_files["bottleneck"] = bottleneck_path

        return output_files

    def _generate_html(self) -> str:
        """生成 HTML 报告"""
        html_path = os.path.join(self.output_dir, "report.html")
        generate_html_report(self.specimens, output_path=html_path, title="病理标本流转分析报告")
        return html_path

    def _generate_csv(self) -> dict:
        """生成 CSV 数据"""
        output_files = {}

        # 标本数据 CSV
        specimens_path = os.path.join(self.output_dir, "specimens.csv")
        with open(specimens_path, "w", encoding="utf-8") as f:
            f.write("标本ID,科室,采集时间,报告时间,总时长(分钟)\n")
            for s in self.specimens:
                duration = ""
                if s.report_time and s.collection_time:
                    duration = str((s.report_time - s.collection_time).total_seconds() / 60)
                f.write(
                    f"{s.specimen_id},{s.department},"
                    f"{s.collection_time.isoformat() if s.collection_time else ''},"
                    f"{s.report_time.isoformat() if s.report_time else ''},"
                    f"{duration}\n"
                )
        output_files["specimens"] = specimens_path

        # 节点统计 CSV
        node_stats_path = os.path.join(self.output_dir, "node_stats.csv")
        with open(node_stats_path, "w", encoding="utf-8") as f:
            f.write("节点ID,节点名称,处理标本数,平均停留时间,最大停留时间,服务率\n")
            for node_id, stats in self.analyzer.node_stats.items():
                f.write(
                    f"{stats.node_id},{stats.node_name},{stats.total_specimens},"
                    f"{stats.avg_residence_time:.2f},{stats.max_residence_time:.2f},"
                    f"{stats.service_rate:.2f}\n"
                )
        output_files["node_stats"] = node_stats_path

        return output_files
