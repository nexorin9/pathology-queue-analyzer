"""
节点级统计分析

计算各节点的平均停留时间、WIP（工作中数量）、服务率等指标
"""

from dataclasses import dataclass
from typing import Optional

from ..models import Specimen, SpecimenEvent
from ..constants import NODE_ID_TO_NAME, NODE_SEQUENCE


@dataclass
class NodeStatistics:
    """节点统计结果"""

    node_id: str
    node_name: str

    # 数量统计
    total_specimens: int = 0  # 处理标本总数

    # 时间统计（分钟）
    avg_residence_time: float = 0.0  # 平均停留时间
    max_residence_time: float = 0.0  # 最大停留时间
    min_residence_time: float = 0.0  # 最小停留时间

    # WIP（工作中数量）统计
    avg_wip: float = 0.0  # 平均在岗数量
    max_wip: float = 0.0  # 最大在岗数量

    # 服务率
    service_rate: float = 0.0  # 服务率（标本/小时）

    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "node_id": self.node_id,
            "node_name": self.node_name,
            "total_specimens": self.total_specimens,
            "avg_residence_time": round(self.avg_residence_time, 2),
            "max_residence_time": round(self.max_residence_time, 2),
            "min_residence_time": round(self.min_residence_time, 2),
            "avg_wip": round(self.avg_wip, 2),
            "max_wip": round(self.max_wip, 2),
            "service_rate": round(self.service_rate, 2),
        }


class NodeStatisticsCalculator:
    """节点统计计算器"""

    def __init__(self, specimens: list[Specimen]):
        """
        初始化计算器

        Args:
            specimens: 标本列表
        """
        self.specimens = specimens

    def calculate_node_stats(self, node_id: str) -> NodeStatistics:
        """
        计算指定节点的统计信息

        Args:
            node_id: 节点ID

        Returns:
            节点统计结果
        """
        node_name = NODE_ID_TO_NAME.get(node_id, node_id)

        # 收集该节点的所有停留时间
        residence_times = []

        for specimen in self.specimens:
            # 获取该节点的事件
            node_events = specimen.get_node_events(node_id)
            if len(node_events) >= 2:
                arrival = node_events[0].timestamp
                departure = node_events[1].timestamp
                residence_time = (departure - arrival).total_seconds() / 60
                residence_times.append(residence_time)

        if not residence_times:
            return NodeStatistics(node_id=node_id, node_name=node_name)

        total = len(residence_times)
        avg_time = sum(residence_times) / total
        max_time = max(residence_times)
        min_time = min(residence_times)

        # 估算 WIP：基于 Little's Law
        # WIP = λ * W（到达率 × 平均停留时间）
        # 这里简化处理，WIP = 总停留时间 / 总模拟时间 / 容量因子
        # 由于没有真实的时间戳，我们用平均值估算
        avg_wip = avg_time / 60 * 0.5  # 简化估算

        # 服务率 = 处理的标本数 / 总时间（小时）
        # 估算总模拟时间为 7 天 * 9 小时 = 63 小时
        total_hours = 7 * 9
        service_rate = total / total_hours if total_hours > 0 else 0

        return NodeStatistics(
            node_id=node_id,
            node_name=node_name,
            total_specimens=total,
            avg_residence_time=avg_time,
            max_residence_time=max_time,
            min_residence_time=min_time,
            avg_wip=avg_wip,
            max_wip=avg_wip * 2,  # 简化估算最大WIP
            service_rate=service_rate,
        )

    def calculate_all_nodes(self) -> dict[str, NodeStatistics]:
        """
        计算所有节点的统计信息

        Returns:
            {节点ID: 统计结果} 的字典
        """
        results = {}
        for node_id in NODE_SEQUENCE:
            results[node_id] = self.calculate_node_stats(node_id)
        return results
