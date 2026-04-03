from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

from .specimen_event import SpecimenEvent


@dataclass
class Specimen:
    """病理标本模型，记录标本从采集到报告的完整流转信息"""

    specimen_id: str
    collection_time: datetime
    department: str
    events: list[SpecimenEvent] = field(default_factory=list)
    report_time: Optional[datetime] = None

    def add_event(self, event: SpecimenEvent) -> None:
        """添加标本事件"""
        self.events.append(event)

    def get_duration_minutes(self) -> Optional[float]:
        """计算标本从采集到报告的总时长（分钟）"""
        if self.report_time is None:
            return None
        delta = self.report_time - self.collection_time
        return delta.total_seconds() / 60

    def get_node_events(self, node_id: str) -> list[SpecimenEvent]:
        """获取指定节点的所有事件"""
        return [e for e in self.events if e.node_id == node_id]

    def get_arrival_time(self, node_id: str) -> Optional[datetime]:
        """获取标本到达指定节点的时间"""
        arrivals = [e.timestamp for e in self.events if e.node_id == node_id and e.event_type == "arrival"]
        return arrivals[0] if arrivals else None

    def get_departure_time(self, node_id: str) -> Optional[datetime]:
        """获取标本离开指定节点的时间"""
        departures = [e.timestamp for e in self.events if e.node_id == node_id and e.event_type == "departure"]
        return departures[-1] if departures else None

    def __repr__(self) -> str:
        duration = self.get_duration_minutes()
        duration_str = f"{duration:.1f}min" if duration is not None else "pending"
        return f"Specimen(id={self.specimen_id}, dept={self.department}, duration={duration_str})"
