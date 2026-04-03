"""
模拟器单元测试

验证随机时间生成、工作时段约束、超时注入等功能
"""

import pytest
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.simulator.random_utils import (
    sample_exponential,
    sample_normal,
    sample_uniform,
    sample_service_time,
    set_random_seed,
)


class TestRandomUtils:
    """随机工具函数测试"""

    def test_sample_exponential_positive(self):
        """测试指数分布返回正值"""
        set_random_seed(42)
        for _ in range(100):
            value = sample_exponential(5.0)
            assert value > 0, "指数分布采样应该返回正值"

    def test_sample_exponential_mean(self):
        """测试指数分布均值"""
        set_random_seed(42)
        samples = [sample_exponential(10.0) for _ in range(1000)]
        avg = sum(samples) / len(samples)
        # 指数分布均值应接近参数值
        assert 8 < avg < 12, f"平均值 {avg} 应该在 8-12 范围内"

    def test_sample_normal_positive(self):
        """测试正态分布返回正值"""
        set_random_seed(42)
        for _ in range(100):
            value = sample_normal(10.0, 2.0)
            assert value > 0, "正态分布采样应该返回正值"

    def test_sample_normal_mean(self):
        """测试正态分布均值"""
        set_random_seed(42)
        samples = [sample_normal(10.0, 2.0) for _ in range(1000)]
        avg = sum(samples) / len(samples)
        # 正态分布均值应接近参数值
        assert 9 < avg < 11, f"平均值 {avg} 应该在 9-11 范围内"

    def test_sample_uniform(self):
        """测试均匀分布"""
        set_random_seed(42)
        samples = [sample_uniform(5.0, 15.0) for _ in range(100)]
        for s in samples:
            assert 5.0 <= s <= 15.0, f"采样值 {s} 应该在 5-15 范围内"
        avg = sum(samples) / len(samples)
        assert 9 < avg < 11, f"平均值 {avg} 应该在 9-11 范围内"

    def test_sample_service_time_exponential(self):
        """测试 sample_service_time 指数分布"""
        set_random_seed(42)
        value = sample_service_time("exponential", (5.0,))
        assert value > 0

    def test_sample_service_time_normal(self):
        """测试 sample_service_time 正态分布"""
        set_random_seed(42)
        value = sample_service_time("normal", (10.0, 2.0))
        assert value > 0

    def test_sample_service_time_uniform(self):
        """测试 sample_service_time 均匀分布"""
        set_random_seed(42)
        value = sample_service_time("uniform", (5.0, 15.0))
        assert 5.0 <= value <= 15.0


class TestSimulatorConfig:
    """模拟器配置测试"""

    def test_config_defaults(self):
        """测试默认配置"""
        from src.simulator.config import SimulatorConfig

        config = SimulatorConfig()
        assert config.simulation_days == 7
        assert config.specimens_per_day == 50
        assert config.arrival_rate == 2.0

    def test_config_validation_days(self):
        """测试天数验证"""
        from src.simulator.config import SimulatorConfig

        with pytest.raises(ValueError):
            SimulatorConfig(simulation_days=0)

    def test_config_validation_rate(self):
        """测试到达率验证"""
        from src.simulator.config import SimulatorConfig

        with pytest.raises(ValueError):
            SimulatorConfig(arrival_rate=0)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
