"""
分析器单元测试

验证瓶颈识别、SLA 检测、科室聚合等功能
"""

import pytest
import sys
import os
from datetime import datetime, timedelta

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.models import Specimen, SpecimenEvent
from src.analyzer import (
    NodeStatistics,
    NodeStatisticsCalculator,
    identify_bottlenecks,
    SLADetector,
    SLAViolation,
    aggregate_by_dept,
    DeptStatistics,
)


class TestNodeStatistics:
    """节点统计测试"""

    def test_node_statistics_creation(self):
        """测试节点统计创建"""
        stats = NodeStatistics(
            node_id="C001",
            node_name="采集",
            total_specimens=100,
            avg_residence_time=5.0,
            max_residence_time=10.0,
            min_residence_time=2.0,
            avg_wip=0.5,
            max_wip=1.0,
            service_rate=2.0,
        )
        assert stats.node_id == "C001"
        assert stats.total_specimens == 100
        assert stats.avg_residence_time == 5.0

    def test_node_statistics_to_dict(self):
        """测试节点统计转换为字典"""
        stats = NodeStatistics(
            node_id="C001",
            node_name="采集",
            total_specimens=100,
            avg_residence_time=5.0,
        )
        d = stats.to_dict()
        assert d["node_id"] == "C001"
        assert d["total_specimens"] == 100


class TestSLADetector:
    """SLA 检测器测试"""

    def test_sla_violation_creation(self):
        """测试 SLA 违规创建"""
        violation = SLAViolation(
            specimen_id="SP001",
            node_id="C001",
            node_name="采集",
            threshold_minutes=60.0,
            actual_minutes=90.0,
            violation_type="node",
        )
        assert violation.specimen_id == "SP001"
        assert violation.actual_minutes == 90.0

    def test_detect_no_violation(self):
        """测试无违规情况"""
        # 创建正常标本（停留时间在阈值内）
        specimen = Specimen(
            specimen_id="SP001",
            collection_time=datetime(2026, 4, 1, 8, 0, 0),
            department="内科",
        )
        # 添加事件：采集节点，停留30分钟（在60分钟阈值内）
        specimen.add_event(SpecimenEvent(
            specimen_id="SP001",
            node_id="C001",
            timestamp=datetime(2026, 4, 1, 8, 0, 0),
            event_type="arrival",
        ))
        specimen.add_event(SpecimenEvent(
            specimen_id="SP001",
            node_id="C001",
            timestamp=datetime(2026, 4, 1, 8, 30, 0),
            event_type="departure",
        ))

        detector = SLADetector([specimen])
        violations = detector.detect_node_violations(specimen)
        assert len(violations) == 0


class TestDeptStatistics:
    """科室统计测试"""

    def test_dept_statistics_creation(self):
        """测试科室统计创建"""
        stats = DeptStatistics(
            department="内科",
            specimen_count=100,
            avg_total_duration=480.0,
            max_total_duration=600.0,
            min_total_duration=360.0,
            violation_count=5,
            violation_rate=0.05,
        )
        assert stats.department == "内科"
        assert stats.specimen_count == 100

    def test_dept_statistics_to_dict(self):
        """测试科室统计转换为字典"""
        stats = DeptStatistics(
            department="内科",
            specimen_count=100,
        )
        d = stats.to_dict()
        assert d["department"] == "内科"
        assert d["specimen_count"] == 100


class TestBottleneck:
    """瓶颈识别测试"""

    def test_identify_bottlenecks(self):
        """测试瓶颈识别"""
        node_stats = {
            "C001": NodeStatistics(
                node_id="C001",
                node_name="采集",
                avg_residence_time=5.0,
            ),
            "C002": NodeStatistics(
                node_id="C002",
                node_name="运输",
                avg_residence_time=15.0,
            ),
            "C003": NodeStatistics(
                node_id="C003",
                node_name="固定",
                avg_residence_time=480.0,
            ),
        }

        bottlenecks = identify_bottlenecks(node_stats, top_n=2)
        assert len(bottlenecks) == 2
        # 应该按 avg_residence_time 降序排列
        assert bottlenecks[0].node_id == "C003"
        assert bottlenecks[1].node_id == "C002"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
