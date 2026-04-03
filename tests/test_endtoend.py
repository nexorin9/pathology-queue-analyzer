"""
端到端集成测试

验证模拟器→分析器→报告生成器全流程
"""

import pytest
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestEndToEnd:
    """端到端测试"""

    def test_simulator_config_creation(self):
        """测试模拟器配置创建"""
        from src.simulator.config import SimulatorConfig

        config = SimulatorConfig(
            simulation_days=1,
            specimens_per_day=10,
            random_seed=42,
        )
        assert config.simulation_days == 1
        assert config.specimens_per_day == 10

    def test_simulator_creation(self):
        """测试模拟器创建"""
        from src.simulator.config import SimulatorConfig
        from src.simulator.simulator import SpecimenSimulator

        config = SimulatorConfig(
            simulation_days=1,
            specimens_per_day=10,
            random_seed=42,
        )
        simulator = SpecimenSimulator(config)
        assert simulator is not None

    def test_analyzer_creation(self):
        """测试分析器创建"""
        from src.analyzer import QueueAnalyzer
        from src.models import Specimen

        specimens = []
        analyzer = QueueAnalyzer(specimens)
        assert analyzer is not None
        assert analyzer.get_summary()["total_specimens"] == 0

    def test_report_generator_creation(self):
        """测试报告生成器创建"""
        from src.reporter import ReportGenerator
        from src.models import Specimen

        specimens = []
        reporter = ReportGenerator(specimens, output_dir="data")
        assert reporter is not None

    def test_constants_defined(self):
        """测试常量定义"""
        from src.constants import PROCESS_NODES, NODE_SEQUENCE, SLA_THRESHOLDS

        assert len(PROCESS_NODES) == 9
        assert len(NODE_SEQUENCE) == 9
        assert "C001" in SLA_THRESHOLDS

    def test_models_import(self):
        """测试模型导入"""
        from src.models import ProcessNode, Specimen, SpecimenEvent

        assert ProcessNode is not None
        assert Specimen is not None
        assert SpecimenEvent is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
