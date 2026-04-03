"""
排队论指标汇总分析器

整合节点统计、瓶颈识别、SLA 检测、科室聚合，输出综合分析报告
"""

from typing import Optional

from ..models import Specimen
from .node_stats import NodeStatisticsCalculator
from .bottleneck import identify_bottlenecks, get_bottleneck_report
from .sla import SLADetector
from .dept_aggregator import aggregate_by_dept, get_dept_report, DeptStatistics


class QueueAnalyzer:
    """排队论指标汇总分析器"""

    def __init__(self, specimens: list[Specimen]):
        """
        初始化分析器

        Args:
            specimens: 标本列表
        """
        self.specimens = specimens

        # 初始化各模块
        self.node_stats_calculator = NodeStatisticsCalculator(specimens)
        self.sla_detector = SLADetector(specimens)

        # 预计算
        self._node_stats: Optional[dict] = None
        self._dept_stats: Optional[dict[str, DeptStatistics]] = None

    @property
    def node_stats(self) -> dict:
        """获取节点统计数据（懒加载）"""
        if self._node_stats is None:
            self._node_stats = self.node_stats_calculator.calculate_all_nodes()
        return self._node_stats

    @property
    def dept_stats(self) -> dict[str, DeptStatistics]:
        """获取科室统计数据（懒加载）"""
        if self._dept_stats is None:
            self._dept_stats = aggregate_by_dept(self.specimens, self.sla_detector)
        return self._dept_stats

    def get_summary(self) -> dict:
        """
        获取分析汇总

        Returns:
            包含各维度统计的字典
        """
        return {
            "total_specimens": len(self.specimens),
            "node_stats": {
                node_id: stats.to_dict() for node_id, stats in self.node_stats.items()
            },
            "sla_summary": self.sla_detector.get_violation_summary(),
            "dept_stats": {
                dept: stats.to_dict() for dept, stats in self.dept_stats.items()
            },
        }

    def get_full_report(self) -> str:
        """
        获取完整分析报告

        Returns:
            格式化的完整报告字符串
        """
        lines = []

        # 标题
        lines.append("=" * 70)
        lines.append("病理标本流转排队论分析报告")
        lines.append("=" * 70)
        lines.append("")

        # 1. 总体概览
        lines.append("【一、总体概览】")
        lines.append(f"  分析标本总数: {len(self.specimens)}")
        lines.append("")

        # 2. SLA 违规汇总
        lines.append("【二、SLA 违规汇总】")
        sla_summary = self.sla_detector.get_violation_summary()
        lines.append(f"  总违规次数: {sla_summary['total_violations']}")
        lines.append(f"  违规率: {sla_summary['violation_rate'] * 100:.2f}%")
        lines.append("")

        # 按节点分类的违规
        if sla_summary["by_node"]:
            lines.append("  各节点违规情况：")
            for node_id, node_data in sla_summary["by_node"].items():
                lines.append(
                    f"    - {node_data['node_name']}: "
                    f"{node_data['violation_count']} 次 "
                    f"(超时率 {node_data['violation_rate'] * 100:.2f}%)"
                )
        lines.append("")

        # 3. 瓶颈节点
        lines.append("【三、瓶颈节点分析】")
        bottlenecks = identify_bottlenecks(self.node_stats, top_n=3)
        for i, node in enumerate(bottlenecks, 1):
            lines.append(
                f"  {i}. {node.node_name}: "
                f"平均停留 {node.avg_residence_time:.1f} 分钟, "
                f"WIP {node.avg_wip:.2f}"
            )
        lines.append("")

        # 4. 科室分布
        lines.append("【四、科室分布】")
        dept_list = sorted(
            self.dept_stats.values(), key=lambda x: x.specimen_count, reverse=True
        )
        for dept in dept_list[:5]:  # 只显示前5
            lines.append(
                f"  - {dept.department}: {dept.specimen_count} 例 "
                f"(平均时长 {dept.avg_total_duration:.1f} 分钟, "
                f"超时率 {dept.violation_rate * 100:.2f}%)"
            )
        lines.append("")

        # 5. 节点详情
        lines.append("【五、各节点详情】")
        for node_id in self.node_stats:
            stats = self.node_stats[node_id]
            lines.append(f"  {stats.node_name}（{stats.node_id}）:")
            lines.append(f"    处理标本: {stats.total_specimens}")
            lines.append(f"    平均停留: {stats.avg_residence_time:.1f} 分钟")
            lines.append(f"    最大停留: {stats.max_residence_time:.1f} 分钟")
            lines.append(f"    服务率: {stats.service_rate:.2f} 标本/小时")
            lines.append("")

        lines.append("=" * 70)

        return "\n".join(lines)
