"""
标本时间轴甘特图

使用 matplotlib 生成标本时间轴甘特图（各节点用不同颜色条块，标注时间戳）
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.colors import to_rgba
from typing import Optional

from ..models import Specimen
from ..constants import NODE_ID_TO_NAME, NODE_SEQUENCE


# 节点颜色映射
NODE_COLORS = {
    "C001": "#FF6B6B",  # 采集 - 红色
    "C002": "#4ECDC4",  # 运输 - 青色
    "C003": "#45B7D1",  # 固定 - 蓝色
    "C004": "#96CEB4",  # 脱水 - 绿色
    "C005": "#FFEAA7",  # 包埋 - 黄色
    "C006": "#DDA0DD",  # 切片 - 紫色
    "C007": "#98D8C8",  # 染色 - 薄荷绿
    "C008": "#F7DC6F",  # 阅片 - 金色
    "C009": "#BB8FCE",  # 报告 - 淡紫色
}


def plot_gantt(
    specimens: list[Specimen],
    output_path: Optional[str] = None,
    title: str = "病理标本流转甘特图",
    max_specimens: int = 20,
    figsize: tuple = (16, 10),
) -> plt.Figure:
    """
    绘制标本时间轴甘特图

    Args:
        specimens: 标本列表
        output_path: 输出文件路径，None 则不保存
        title: 图表标题
        max_specimens: 最多显示的标本数量（避免过于拥挤）
        figsize: 图形尺寸

    Returns:
        matplotlib Figure 对象
    """
    if not specimens:
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.text(0.5, 0.5, "无标本数据", ha="center", va="center", fontsize=16)
        ax.axis("off")
        return fig

    # 限制显示数量
    display_specimens = specimens[:max_specimens]

    fig, ax = plt.subplots(figsize=figsize)

    # 设置中文字体（如果可用）
    plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Arial Unicode MS"]
    plt.rcParams["axes.unicode_minus"] = False

    # 绘制每个标本的时间条
    y_base = len(display_specimens)
    for idx, specimen in enumerate(display_specimens):
        y_pos = y_base - idx

        # 获取各节点事件
        for node_id in NODE_SEQUENCE:
            node_events = specimen.get_node_events(node_id)
            if len(node_events) < 2:
                continue

            arrival = node_events[0].timestamp
            departure = node_events[1].timestamp

            # 转换为小时（从采集时间开始）
            start_hour = (arrival - specimen.collection_time).total_seconds() / 3600
            duration_hour = (departure - arrival).total_seconds() / 3600

            # 绘制条形
            color = NODE_COLORS.get(node_id, "#888888")
            ax.barh(
                y_pos,
                duration_hour,
                left=start_hour,
                height=0.6,
                color=color,
                edgecolor="white",
                linewidth=0.5,
            )

            # 在条形上标注节点名称（第一个节点）
            if node_id == NODE_SEQUENCE[0]:
                ax.text(
                    start_hour + duration_hour / 2,
                    y_pos,
                    NODE_ID_TO_NAME.get(node_id, node_id),
                    ha="center",
                    va="center",
                    fontsize=6,
                    color="white",
                    fontweight="bold",
                )

    # 设置 Y 轴
    ax.set_yticks(range(1, y_base + 1))
    ax.set_yticklabels([f"标本 {s.specimen_id[-4:]}" for s in display_specimens], fontsize=8)

    # 设置 X 轴（小时）
    max_time = 0
    for specimen in display_specimens:
        if specimen.report_time and specimen.collection_time:
            duration = (specimen.report_time - specimen.collection_time).total_seconds() / 3600
            max_time = max(max_time, duration)

    # X 轴刻度（每24小时一天）
    x_ticks = range(0, int(max_time) + 1, 24)
    ax.set_xticks(x_ticks)
    ax.set_xticklabels([f"{h}h" for h in x_ticks], fontsize=8)

    # 添加日期分隔线（每24小时）
    for x in x_ticks:
        ax.axvline(x=x, color="gray", linestyle="--", linewidth=0.5, alpha=0.5)

    # 标题和标签
    ax.set_title(title, fontsize=14, fontweight="bold", pad=10)
    ax.set_xlabel("时间（从采集开始）", fontsize=10)
    ax.set_ylabel("标本", fontsize=10)

    # 创建图例
    legend_patches = [
        mpatches.Patch(color=color, label=NODE_ID_TO_NAME.get(node_id, node_id))
        for node_id, color in NODE_COLORS.items()
    ]
    ax.legend(
        handles=legend_patches,
        loc="upper right",
        bbox_to_anchor=(1.15, 1),
        fontsize=8,
        title="流程节点",
        title_fontsize=9,
    )

    # 调整布局
    plt.tight_layout()

    # 保存
    if output_path:
        fig.savefig(output_path, dpi=150, bbox_inches="tight")

    return fig
