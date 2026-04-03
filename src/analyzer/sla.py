"""
SLA 超时事件检测

根据配置的 SLA 时间阈值标记超时标本
"""

from dataclasses import dataclass
from typing import Optional

from ..models import Specimen, SpecimenEvent
from ..constants import NODE_ID_TO_NAME, NODE_SEQUENCE, SLA_THRESHOLDS, TOTAL_SLA_THRESHOLD_MINUTES


@dataclass
class SLAViolation:
    """SLA 违规记录"""

    specimen_id: str
    node_id: str
    node_name: str
    threshold_minutes: float
    actual_minutes: float
    violation_type: str  # "node" 或 "total"


class SLADetector:
    """SLA 超时检测器"""

    def __init__(
        self,
        specimens: list[Specimen],
        sla_thresholds: Optional[dict[str, float]] = None,
        total_sla_threshold: Optional[float] = None,
    ):
        """
        初始化检测器

        Args:
            specimens: 标本列表
            sla_thresholds: 各节点 SLA 阈值（分钟），None 使用默认配置
            total_sla_threshold: 总流程 SLA 阈值（分钟），None 使用默认配置
        """
        self.specimens = specimens
        self.sla_thresholds = sla_thresholds or SLA_THRESHOLDS
        self.total_sla_threshold = (
            total_sla_threshold or TOTAL_SLA_THRESHOLD_MINUTES
        )

    def detect_node_violations(self, specimen: Specimen) -> list[SLAViolation]:
        """
        检测标本在各节点的超时违规

        Args:
            specimen: 标本对象

        Returns:
            违规记录列表
        """
        violations = []

        for node_id in NODE_SEQUENCE:
            if node_id not in self.sla_thresholds:
                continue

            node_events = specimen.get_node_events(node_id)
            if len(node_events) < 2:
                continue

            arrival = node_events[0].timestamp
            departure = node_events[1].timestamp
            residence_time = (departure - arrival).total_seconds() / 60

            threshold = self.sla_thresholds[node_id]
            if residence_time > threshold:
                violations.append(
                    SLAViolation(
                        specimen_id=specimen.specimen_id,
                        node_id=node_id,
                        node_name=NODE_ID_TO_NAME.get(node_id, node_id),
                        threshold_minutes=threshold,
                        actual_minutes=residence_time,
                        violation_type="node",
                    )
                )

        return violations

    def detect_total_violations(self, specimen: Specimen) -> list[SLAViolation]:
        """
        检测标本总流程超时违规

        Args:
            specimen: 标本对象

        Returns:
            违规记录列表（最多一条）
        """
        violations = []

        if specimen.report_time and specimen.collection_time:
            total_time = (
                specimen.report_time - specimen.collection_time
            ).total_seconds() / 60

            if total_time > self.total_sla_threshold:
                violations.append(
                    SLAViolation(
                        specimen_id=specimen.specimen_id,
                        node_id="TOTAL",
                        node_name="全流程",
                        threshold_minutes=self.total_sla_threshold,
                        actual_minutes=total_time,
                        violation_type="total",
                    )
                )

        return violations

    def detect_all_violations(self) -> list[SLAViolation]:
        """
        检测所有标本的所有违规

        Returns:
            所有违规记录列表
        """
        all_violations = []

        for specimen in self.specimens:
            # 节点级违规
            all_violations.extend(self.detect_node_violations(specimen))
            # 总流程违规
            all_violations.extend(self.detect_total_violations(specimen))

        return all_violations

    def get_violation_summary(self) -> dict:
        """
        获取违规汇总统计

        Returns:
            违规汇总字典
        """
        violations = self.detect_all_violations()

        # 按节点分组
        by_node = {}
        for v in violations:
            if v.node_id not in by_node:
                by_node[v.node_id] = []
            by_node[v.node_id].append(v)

        # 汇总统计
        summary = {
            "total_violations": len(violations),
            "total_specimens": len(self.specimens),
            "violation_rate": len(violations) / len(self.specimens)
            if self.specimens
            else 0,
            "by_node": {},
        }

        for node_id, node_violations in by_node.items():
            node_name = NODE_ID_TO_NAME.get(node_id, node_id)
            summary["by_node"][node_id] = {
                "node_name": node_name,
                "violation_count": len(node_violations),
                "violation_rate": len(node_violations) / len(self.specimens)
                if self.specimens
                else 0,
                "avg_excess": sum(v.actual_minutes - v.threshold_minutes for v in node_violations)
                / len(node_violations)
                if node_violations
                else 0,
            }

        return summary
