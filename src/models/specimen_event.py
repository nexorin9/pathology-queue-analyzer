from dataclasses import dataclass
from datetime import datetime
from typing import Literal


@dataclass
class SpecimenEvent:
    """病理标本事件模型，记录标本在某一节点的到达/离开事件"""

    specimen_id: str
    node_id: str
    timestamp: datetime
    event_type: Literal["arrival", "departure", "delay", "sla_violation"]

    def __repr__(self) -> str:
        return (
            f"SpecimenEvent(specimen={self.specimen_id}, "
            f"node={self.node_id}, {self.event_type} at {self.timestamp})"
        )
