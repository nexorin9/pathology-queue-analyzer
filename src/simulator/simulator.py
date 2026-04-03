"""
病理标本流转模拟器

核心模拟器类，实现标本从采集到报告的全流程模拟
"""

import json
from datetime import datetime, timedelta
from typing import Optional

from ..constants import PROCESS_NODES, NODE_SEQUENCE, NODE_ID_TO_NAME
from ..models import Specimen, SpecimenEvent
from .config import SimulatorConfig
from .random_utils import (
    set_random_seed,
    sample_service_time,
    sample_poisson_arrivals,
    sample_weighted_choice,
)


class SpecimenSimulator:
    """病理标本流转模拟器"""

    def __init__(self, config: Optional[SimulatorConfig] = None):
        """
        初始化模拟器

        Args:
            config: 模拟器配置，默认使用 SimulatorConfig()
        """
        self.config = config or SimulatorConfig()

        # 设置随机种子
        if self.config.random_seed is not None:
            set_random_seed(self.config.random_seed)

        # 初始化节点字典（方便查找）
        self.nodes = {node["node_id"]: node for node in PROCESS_NODES}

        # 存储生成的标本列表
        self.specimens: list[Specimen] = []

        # 当前模拟时间
        self.current_time: datetime = datetime(2026, 4, 1, 8, 0, 0)

        # 工作时段配置
        self.work_start_hour = self.config.work_start_hour
        self.work_end_hour = self.config.work_end_hour

    def _is_within_work_hours(self, dt: datetime) -> bool:
        """
        检查时间是否在工作时段内

        Args:
            dt: 待检查的时间

        Returns:
            是否在工作时段内
        """
        # 检查是否是周末
        if dt.weekday() >= 5:  # 周六、周日
            return self.config.weekend_processing

        # 检查时间是否在工作时段
        hour = dt.hour
        return self.work_start_hour <= hour < self.work_end_hour

    def _get_next_work_time(self, dt: datetime) -> datetime:
        """
        获取下一个工作时段开始时间

        Args:
            dt: 当前时间

        Returns:
            下一个工作时段开始时间
        """
        if self._is_within_work_hours(dt):
            return dt

        # 向前推进到下一个工作日
        next_time = dt.replace(hour=self.work_start_hour, minute=0, second=0)

        # 如果当前时间在工作时段之后，推进到明天
        if dt.hour >= self.work_end_hour or dt.hour < self.work_start_hour:
            next_time = next_time + timedelta(days=1)

        # 跳过周末
        while next_time.weekday() >= 5 and not self.config.weekend_processing:
            next_time = next_time + timedelta(days=1)

        return next_time

    def _wait_until_work_hours(self, dt: datetime) -> datetime:
        """
        等待直到进入工作时段

        Args:
            dt: 当前时间

        Returns:
            进入工作时段后的时间
        """
        if self._is_within_work_hours(dt):
            return dt

        # 如果当前不在工作时段，跳到下一个工作时段开始
        return self._get_next_work_time(dt)

    def _generate_specimen_id(self, index: int) -> str:
        """
        生成标本ID

        Args:
            index: 标本序号

        Returns:
            标本ID，格式：SP2026040100001
        """
        date_str = self.current_time.strftime("%Y%m%d")
        return f"SP{date_str}{index:04d}"

    def _generate_specimen_events(
        self,
        specimen: Specimen,
        arrival_time: datetime,
        speed_factor: float = 1.0,
    ) -> None:
        """
        为标本生成在各节点的到达/离开事件

        Args:
            specimen: 标本对象
            arrival_time: 采集时间
            speed_factor: 服务速率因子（用于调整服务时间）
        """
        current_time = arrival_time

        for node_id in NODE_SEQUENCE:
            node = self.nodes[node_id]

            # 节点开始服务时间（可能需要等待）
            service_start = self._wait_until_work_hours(current_time)

            # 计算服务时间
            dist = node["service_time_dist"]
            params = node["service_time_params"]

            # 应用速率因子调整
            if speed_factor != 1.0:
                # 调整参数中的均值
                if dist == "exponential":
                    params = (params[0] / speed_factor,)
                elif dist == "normal":
                    params = (params[0] / speed_factor, params[1] / speed_factor)
                elif dist == "uniform":
                    params = (params[0] / speed_factor, params[1] / speed_factor)

            service_duration = sample_service_time(dist, params)

            # 添加到达事件
            arrival_event = SpecimenEvent(
                specimen_id=specimen.specimen_id,
                node_id=node_id,
                timestamp=service_start,
                event_type="arrival",
            )
            specimen.add_event(arrival_event)

            # 服务结束时间
            service_end = service_start + timedelta(minutes=service_duration)

            # 添加离开事件
            departure_event = SpecimenEvent(
                specimen_id=specimen.specimen_id,
                node_id=node_id,
                timestamp=service_end,
                event_type="departure",
            )
            specimen.add_event(departure_event)

            # 下一个节点的到达时间 = 当前节点离开时间
            current_time = service_end

        # 设置报告时间（最后一个节点离开时间）
        specimen.report_time = current_time

    def _generate_specimen(
        self,
        specimen_id: str,
        collection_time: datetime,
        department: str,
    ) -> Specimen:
        """
        生成单个标本的完整流转记录

        Args:
            specimen_id: 标本ID
            collection_time: 采集时间
            department: 送检科室

        Returns:
            完整的标本对象
        """
        specimen = Specimen(
            specimen_id=specimen_id,
            collection_time=collection_time,
            department=department,
        )

        # 获取该节点的服务速率因子
        # 简化处理：使用平均速率因子
        avg_speed_factor = sum(self.config.node_speed_factors.values()) / len(
            self.config.node_speed_factors
        )

        # 生成事件序列
        self._generate_specimen_events(specimen, collection_time, avg_speed_factor)

        return specimen

    def run(self) -> list[Specimen]:
        """
        运行模拟

        Returns:
            生成的标本列表
        """
        self.specimens = []
        specimen_index = 1

        # 模拟天数
        for day in range(self.config.simulation_days):
            # 计算当前日期
            current_date = datetime(2026, 4, 1) + timedelta(days=day)
            day_start = current_date.replace(
                hour=self.work_start_hour, minute=0, second=0
            )
            day_end = current_date.replace(
                hour=self.work_end_hour, minute=0, second=0
            )

            # 跳过周末
            if current_date.weekday() >= 5 and not self.config.weekend_processing:
                continue

            # 计算当天的工作时长（分钟）
            work_duration_minutes = (self.work_end_hour - self.work_start_hour) * 60

            # 根据泊松过程生成当天标本数量
            num_specimens = sample_poisson_arrivals(
                self.config.arrival_rate, work_duration_minutes
            )

            # 生成每个标本
            for i in range(num_specimens):
                # 随机生成采集时间
                collection_offset = random.random() * work_duration_minutes
                collection_time = day_start + timedelta(minutes=collection_offset)

                # 随机选择送检科室
                department = sample_weighted_choice(self.config.department_weights)

                # 生成标本ID
                specimen_id = self._generate_specimen_id(specimen_index)

                # 生成标本
                specimen = self._generate_specimen(
                    specimen_id, collection_time, department
                )

                # 注入延迟（如果启用）
                if self.config.enable_delay_injection:
                    self._inject_delays(specimen)

                self.specimens.append(specimen)
                specimen_index += 1

        return self.specimens

    def _inject_delays(self, specimen: Specimen) -> None:
        """
        为标本注入随机延迟

        Args:
            specimen: 标本对象
        """
        for node_id, (prob, delay_minutes) in self.config.delay_config.items():
            if random.random() < prob:
                # 找到该节点的所有离开事件
                for event in specimen.events:
                    if event.node_id == node_id and event.event_type == "departure":
                        # 将离开时间推迟
                        event.timestamp = event.timestamp + timedelta(
                            minutes=delay_minutes
                        )

                # 更新报告时间（如果延迟的是最后一个节点）
                if node_id == NODE_SEQUENCE[-1]:
                    specimen.report_time = specimen.report_time + timedelta(
                        minutes=delay_minutes
                    )

    def to_json(self) -> str:
        """
        将模拟结果序列化为 JSON

        Returns:
            JSON 字符串
        """
        data = {
            "config": {
                "simulation_days": self.config.simulation_days,
                "specimens_per_day": self.config.specimens_per_day,
                "arrival_rate": self.config.arrival_rate,
                "random_seed": self.config.random_seed,
            },
            "specimens": [
                {
                    "specimen_id": s.specimen_id,
                    "collection_time": s.collection_time.isoformat(),
                    "department": s.department,
                    "report_time": s.report_time.isoformat()
                    if s.report_time
                    else None,
                    "duration_minutes": s.get_duration_minutes(),
                    "events": [
                        {
                            "node_id": e.node_id,
                            "node_name": NODE_ID_TO_NAME.get(e.node_id, e.node_id),
                            "timestamp": e.timestamp.isoformat(),
                            "event_type": e.event_type,
                        }
                        for e in s.events
                    ],
                }
                for s in self.specimens
            ],
        }
        return json.dumps(data, ensure_ascii=False, indent=2)

    def save_to_file(self, filepath: str) -> None:
        """
        将模拟结果保存到文件

        Args:
            filepath: 文件路径
        """
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(self.to_json())


# 导入 random 模块（用于 inject_delays）
import random
