"""
随机时间生成工具

提供基于指数分布、正态分布、均匀分布的随机时间采样函数
"""

import random
import numpy as np
from typing import Optional


def set_random_seed(seed: Optional[int] = None) -> None:
    """
    设置随机种子

    Args:
        seed: 随机种子值，None 表示不设置
    """
    if seed is not None:
        random.seed(seed)


def sample_exponential(mean: float) -> float:
    """
    从指数分布采样随机时间

    指数分布常用于模拟独立随机事件的时间间隔（如标本到达）

    Args:
        mean: 平均服务时间（分钟）

    Returns:
        采样得到的随机时间（分钟），始终为正
    """
    if mean <= 0:
        raise ValueError("mean must be positive")
    # 指数分布：使用 Box-Muller 变换或 random.expovariate
    # random.expovariate(lambd) 其中 lambd = 1/mean
    return random.expovariate(1.0 / mean)


def sample_normal(mean: float, std: float) -> float:
    """
    从正态分布采样随机时间

    正态分布适用于大多数服务时间模拟（如固定、脱水、阅片等）

    Args:
        mean: 平均服务时间（分钟）
        std: 标准差（分钟）

    Returns:
        采样得到的随机时间（分钟），始终为正（如果为负则返回 mean）
    """
    if mean <= 0:
        raise ValueError("mean must be positive")
    if std < 0:
        raise ValueError("std must be non-negative")

    # 使用 Box-Muller 变换生成正态分布随机数
    value = random.gauss(mean, std)
    # 确保返回正值
    return max(value, mean * 0.1)  # 至少返回 10% 的均值


def sample_uniform(min_val: float, max_val: float) -> float:
    """
    从均匀分布采样随机时间

    均匀分布适用于有明确上下界的服务时间

    Args:
        min_val: 最小服务时间（分钟）
        max_val: 最大服务时间（分钟）

    Returns:
        采样得到的随机时间（分钟）
    """
    if min_val < 0:
        raise ValueError("min_val must be non-negative")
    if max_val <= min_val:
        raise ValueError("max_val must be greater than min_val")

    return random.uniform(min_val, max_val)


def sample_service_time(dist: str, params: tuple) -> float:
    """
    根据分布类型和服务时间参数采样

    Args:
        dist: 分布类型 ("exponential", "normal", "uniform")
        params: 分布参数元组
            - exponential: (mean,)
            - normal: (mean, std)
            - uniform: (min, max)

    Returns:
        采样得到的随机时间（分钟）
    """
    dist = dist.lower()
    if dist == "exponential":
        if len(params) < 1:
            raise ValueError("exponential distribution requires (mean,)")
        return sample_exponential(params[0])
    elif dist == "normal":
        if len(params) < 2:
            raise ValueError("normal distribution requires (mean, std)")
        return sample_normal(params[0], params[1])
    elif dist == "uniform":
        if len(params) < 2:
            raise ValueError("uniform distribution requires (min, max)")
        return sample_uniform(params[0], params[1])
    else:
        raise ValueError(f"Unknown distribution type: {dist}")


def sample_poisson_arrivals(rate: float, time_window: float) -> int:
    """
    模拟泊松到达过程的标本数量

    泊松过程常用于模拟独立随机事件的发生次数

    Args:
        rate: 到达率（每分钟平均到达数）
        time_window: 时间窗口（分钟）

    Returns:
        在时间窗口内到达的标本数量
    """
    if rate <= 0:
        raise ValueError("rate must be positive")
    if time_window <= 0:
        raise ValueError("time_window must be positive")

    # 泊松分布的均值 = rate * time_window
    mean_arrivals = rate * time_window
    # 使用泊松分布采样
    return np.random.poisson(mean_arrivals)


def sample_weighted_choice(choices: dict) -> str:
    """
    根据权重随机选择

    Args:
        choices: {选项: 权重} 的字典

    Returns:
        选中的选项
    """
    if not choices:
        raise ValueError("choices cannot be empty")

    # 提取选项和权重
    options = list(choices.keys())
    weights = list(choices.values())

    # 验证权重
    total_weight = sum(weights)
    if total_weight <= 0:
        raise ValueError("weights must sum to positive value")

    # 加权随机选择
    return random.choices(options, weights=weights, k=1)[0]
