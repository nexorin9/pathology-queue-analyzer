from dataclasses import dataclass
from typing import Literal


@dataclass
class ProcessNode:
    """病理标本流转流程节点模型"""

    node_id: str
    name: str
    service_time_dist: Literal["exponential", "normal", "uniform"]
    service_time_params: tuple[float, float]
    work_hours: tuple[str, str]
    capacity: int = 1

    @property
    def mean_service_time(self) -> float:
        """返回平均服务时间（基于分布类型）"""
        dist = self.service_time_dist
        params = self.service_time_params
        if dist == "exponential":
            return params[0]
        elif dist == "normal":
            return params[0]
        elif dist == "uniform":
            return (params[0] + params[1]) / 2
        return params[0]

    def __repr__(self) -> str:
        return f"ProcessNode(id={self.node_id}, name={self.name})"
