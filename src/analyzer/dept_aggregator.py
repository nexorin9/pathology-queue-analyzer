"""
科室维度聚合分析

按送检科室聚合统计（各科室标本数量、平均总时长、超时率）
"""

from dataclasses import dataclass
from typing import Optional

from .sla import SLADetector


@dataclass
class DeptStatistics:
    """科室统计结果"""

    department: str
    specimen_count: int = 0
    avg_total_duration: float = 0.0  # 平均总流程时长（分钟）
    max_total_duration: float = 0.0  # 最大总流程时长（分钟）
    min_total_duration: float = 0.0  # 最小总流程时长（分钟）
    violation_count: int = 0  # 超时标本数
    violation_rate: float = 0.0  # 超时率

    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "department": self.department,
            "specimen_count": self.specimen_count,
            "avg_total_duration": round(self.avg_total_duration, 2),
            "max_total_duration": round(self.max_total_duration, 2),
            "min_total_duration": round(self.min_total_duration, 2),
            "violation_count": self.violation_count,
            "violation_rate": round(self.violation_rate, 4),
        }


def aggregate_by_dept(specimens: list, sla_detector: Optional[SLADetector] = None) -> dict[str, DeptStatistics]:
    """
    按送检科室聚合统计

    Args:
        specimens: 标本列表
        sla_detector: SLA 检测器（用于统计超时），None 则不统计超时

    Returns:
        {科室名称: 科室统计} 的字典
    """
    # 按科室分组
    dept_specimens: dict[str, list] = {}
    for specimen in specimens:
        dept = specimen.department
        if dept not in dept_specimens:
            dept_specimens[dept] = []
        dept_specimens[dept].append(specimen)

    # 统计各科室
    results = {}
    for dept, dept_list in dept_specimens.items():
        durations = []
        violation_count = 0

        for specimen in dept_list:
            if specimen.report_time and specimen.collection_time:
                duration = (
                    specimen.report_time - specimen.collection_time
                ).total_seconds() / 60
                durations.append(duration)

            # 统计超时
            if sla_detector:
                violations = sla_detector.detect_all_violations()
                dept_violations = [v for v in violations if v.specimen_id == specimen.specimen_id]
                if dept_violations:
                    violation_count += 1

        total_count = len(dept_list)
        avg_duration = sum(durations) / len(durations) if durations else 0
        max_duration = max(durations) if durations else 0
        min_duration = min(durations) if durations else 0

        results[dept] = DeptStatistics(
            department=dept,
            specimen_count=total_count,
            avg_total_duration=avg_duration,
            max_total_duration=max_duration,
            min_total_duration=min_duration,
            violation_count=violation_count,
            violation_rate=violation_count / total_count if total_count > 0 else 0,
        )

    return results


def get_dept_report(dept_stats: dict[str, DeptStatistics]) -> str:
    """
    生成科室统计报告

    Args:
        dept_stats: 科室统计数据

    Returns:
        格式化的报告字符串
    """
    if not dept_stats:
        return "无科室统计数据"

    lines = [
        "=" * 60,
        "科室维度聚合统计报告",
        "=" * 60,
        "",
        f"{'科室':<10} {'标本数':>8} {'平均时长':>10} {'最大时长':>10} {'超时数':>8} {'超时率':>10}",
        "-" * 60,
    ]

    # 按标本数排序
    sorted_depts = sorted(
        dept_stats.values(), key=lambda x: x.specimen_count, reverse=True
    )

    for dept in sorted_depts:
        lines.append(
            f"{dept.department:<10} {dept.specimen_count:>8} "
            f"{dept.avg_total_duration:>10.1f} {dept.max_total_duration:>10.1f} "
            f"{dept.violation_count:>8} {dept.violation_rate * 100:>9.2f}%"
        )

    lines.append("-" * 60)
    lines.append("")

    # 超时率最高的科室
    if sorted_depts:
        highest_violation = max(sorted_depts, key=lambda x: x.violation_rate)
        lines.append(f"超时率最高：{highest_violation.department} ({highest_violation.violation_rate * 100:.2f}%)")

    # 标本数最多的科室
    if sorted_depts:
        most_specimens = sorted_depts[0]
        lines.append(f"标本数最多：{most_specimens.department} ({most_specimens.specimen_count} 例)")

    lines.append("")
    lines.append("=" * 60)

    return "\n".join(lines)
