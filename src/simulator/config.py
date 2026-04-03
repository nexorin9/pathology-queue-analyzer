"""
模拟器配置类

定义病理标本流转模拟器的所有配置参数
"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class SimulatorConfig:
    """病理标本流转模拟器配置"""

    # 模拟时间参数
    simulation_days: int = 7  # 模拟天数
    specimens_per_day: int = 50  # 每天平均标本数量

    # 标本到达参数
    arrival_rate: float = 2.0  # 标本到达率（每分钟平均到达数）
    arrival_dist: str = "poisson"  # 到达分布：poisson（泊松过程）

    # 各节点服务速率（相对基准速率的倍数）
    # 0.5 表示慢一倍，2.0 表示快一倍
    node_speed_factors: dict = field(default_factory=lambda: {
        "C001": 1.0,  # 采集
        "C002": 1.0,  # 运输
        "C003": 1.0,  # 固定
        "C004": 1.0,  # 脱水
        "C005": 1.0,  # 包埋
        "C006": 1.0,  # 切片
        "C007": 1.0,  # 染色
        "C008": 1.0,  # 阅片
        "C009": 1.0,  # 报告
    })

    # 延迟注入参数（用于模拟异常情况）
    # 格式：{node_id: (delay_probability, delay_minutes)}
    # delay_probability: 延迟发生的概率（0.0-1.0）
    # delay_minutes: 延迟持续时间（分钟）
    delay_config: dict = field(default_factory=lambda: {
        "C001": (0.05, 30),   # 采集：5%概率延迟30分钟
        "C002": (0.10, 20),   # 运输：10%概率延迟20分钟
        "C003": (0.08, 240),  # 固定：8%概率延迟4小时
        "C004": (0.08, 180),  # 脱水：8%概率延迟3小时
        "C005": (0.05, 45),   # 包埋：5%概率延迟45分钟
        "C006": (0.05, 60),   # 切片：5%概率延迟1小时
        "C007": (0.05, 90),   # 染色：5%概率延迟1.5小时
        "C008": (0.10, 120),  # 阅片：10%概率延迟2小时
        "C009": (0.05, 60),   # 报告：5%概率延迟1小时
    })

    # 是否启用延迟注入
    enable_delay_injection: bool = False

    # 送检科室分布（用于生成模拟数据）
    # 格式：{科室名称: 权重}
    department_weights: dict = field(default_factory=lambda: {
        "内科": 0.20,
        "外科": 0.18,
        "妇产科": 0.15,
        "儿科": 0.12,
        "肿瘤科": 0.10,
        "急诊科": 0.10,
        "ICU": 0.08,
        "其他": 0.07,
    })

    # 工作时段
    work_start_hour: int = 8   # 工作开始时间（小时）
    work_end_hour: int = 17    # 工作结束时间（小时）
    weekend_processing: bool = False  # 周末是否处理常规标本

    # 输出配置
    output_dir: str = "data"  # 输出目录
    random_seed: Optional[int] = None  # 随机种子（None 表示不设置）

    # 标本类型分布
    specimen_type_weights: dict = field(default_factory=lambda: {
        "常规": 0.70,
        "快速": 0.20,
        "急诊": 0.10,
    })

    def __post_init__(self):
        """验证配置参数"""
        if self.simulation_days <= 0:
            raise ValueError("simulation_days must be positive")
        if self.specimens_per_day <= 0:
            raise ValueError("specimens_per_day must be positive")
        if self.arrival_rate <= 0:
            raise ValueError("arrival_rate must be positive")
        if not 0 <= self.work_start_hour <= 23:
            raise ValueError("work_start_hour must be 0-23")
        if not 0 <= self.work_end_hour <= 23:
            raise ValueError("work_end_hour must be 0-23")
        if self.work_start_hour >= self.work_end_hour:
            raise ValueError("work_start_hour must be less than work_end_hour")

        # 验证科室权重总和
        dept_weights_sum = sum(self.department_weights.values())
        if abs(dept_weights_sum - 1.0) > 0.01:
            raise ValueError(f"department_weights must sum to 1.0, got {dept_weights_sum}")

        # 验证标本类型权重总和
        type_weights_sum = sum(self.specimen_type_weights.values())
        if abs(type_weights_sum - 1.0) > 0.01:
            raise ValueError(f"specimen_type_weights must sum to 1.0, got {type_weights_sum}")
