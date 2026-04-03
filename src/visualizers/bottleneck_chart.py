"""
瓶颈排名柱状图

使用 matplotlib 生成瓶颈排名柱状图（各节点 WIP/等待时间对比）
"""

import matplotlib.pyplot as plt
import numpy as np
from typing import Optional

from ..analyzer import NodeStatistics
from ..constants import NODE_ID_TO_NAME


def plot_bottleneck_bar(
    node_stats: dict[str, NodeStatistics],
    output_path: Optional[str] = None,
    title: str = "各节点瓶颈分析",
    figsize: tuple = (14, 6),
    top_n: int = 9,
) -> plt.Figure:
    """
    绘制瓶颈排名柱状图

    Args:
        node_stats: {节点ID: 节点统计} 的字典
        output_path: 输出文件路径，None 则不保存
        title: 图表标题
        figsize: 图形尺寸
        top_n: 显示前 N 个节点

    Returns:
        matplotlib Figure 对象
    """
    if not node_stats:
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.text(0.5, 0.5, "无节点数据", ha="center", va="center", fontsize=16)
        ax.axis("off")
        return fig

    # 设置中文字体
    plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Arial Unicode MS"]
    plt.rcParams["axes.unicode_minus"] = False

    # 转换为列表并按平均停留时间排序
    sorted_nodes = sorted(
        node_stats.values(),
        key=lambda x: x.avg_residence_time,
        reverse=True,
    )[:top_n]

    # 准备数据
    node_names = [NODE_ID_TO_NAME.get(n.node_id, n.node_id) for n in sorted_nodes]
    avg_times = [n.avg_residence_time for n in sorted_nodes]
    max_times = [n.max_residence_time for n in sorted_nodes]
    avg_wips = [n.avg_wip for n in sorted_nodes]

    # 创建图形
    fig, axes = plt.subplots(1, 2, figsize=figsize)

    # 子图1：平均停留时间
    ax1 = axes[0]
    x = np.arange(len(node_names))
    bars1 = ax1.bar(x, avg_times, color="#FF6B6B", alpha=0.8, label="平均停留时间")
    bars2 = ax1.bar(x, max_times, color="#FF6B6B", alpha=0.4, label="最大停留时间")

    ax1.set_xlabel("流程节点", fontsize=10)
    ax1.set_ylabel("时间（分钟）", fontsize=10)
    ax1.set_title("各节点停留时间对比", fontsize=12, fontweight="bold")
    ax1.set_xticks(x)
    ax1.set_xticklabels(node_names, rotation=45, ha="right", fontsize=8)
    ax1.legend(fontsize=8)
    ax1.grid(axis="y", alpha=0.3)

    # 在柱子上标注数值
    for bar, val in zip(bars1, avg_times):
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"{val:.0f}",
            ha="center",
            va="bottom",
            fontsize=7,
        )

    # 子图2：平均 WIP
    ax2 = axes[1]
    colors = plt.cm.Reds(np.linspace(0.3, 0.8, len(node_names)))
    bars3 = ax2.bar(x, avg_wips, color=colors, alpha=0.8)

    ax2.set_xlabel("流程节点", fontsize=10)
    ax2.set_ylabel("平均 WIP", fontsize=10)
    ax2.set_title("各节点平均 WIP 对比", fontsize=12, fontweight="bold")
    ax2.set_xticks(x)
    ax2.set_xticklabels(node_names, rotation=45, ha="right", fontsize=8)
    ax2.grid(axis="y", alpha=0.3)

    # 在柱子上标注数值
    for bar, val in zip(bars3, avg_wips):
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"{val:.1f}",
            ha="center",
            va="bottom",
            fontsize=7,
        )

    # 整体标题
    fig.suptitle(title, fontsize=14, fontweight="bold", y=1.02)

    plt.tight_layout()

    # 保存
    if output_path:
        fig.savefig(output_path, dpi=150, bbox_inches="tight")

    return fig
