"""
科室×节点等待时间热力图

使用 matplotlib 生成科室×节点的等待时间热力图，颜色深浅表示等待时长
"""

import matplotlib.pyplot as plt
import numpy as np
from typing import Optional

from ..models import Specimen
from ..constants import NODE_ID_TO_NAME, NODE_SEQUENCE


def plot_heatmap(
    specimens: list[Specimen],
    output_path: Optional[str] = None,
    title: str = "科室×节点等待时间热力图",
    figsize: tuple = (14, 8),
) -> plt.Figure:
    """
    绘制科室×节点等待时间热力图

    Args:
        specimens: 标本列表
        output_path: 输出文件路径，None 则不保存
        title: 图表标题
        figsize: 图形尺寸

    Returns:
        matplotlib Figure 对象
    """
    if not specimens:
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.text(0.5, 0.5, "无标本数据", ha="center", va="center", fontsize=16)
        ax.axis("off")
        return fig

    # 设置中文字体
    plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Arial Unicode MS"]
    plt.rcParams["axes.unicode_minus"] = False

    # 收集所有科室
    departments = set(s.specimen.department for s in specimens if s.specimen.department)
    departments = sorted(list(departments))

    if not departments:
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.text(0.5, 0.5, "无科室数据", ha="center", va="center", fontsize=16)
        ax.axis("off")
        return fig

    # 初始化热力图矩阵
    # 行：科室，列：节点
    heatmap_data = np.zeros((len(departments), len(NODE_SEQUENCE)))
    count_data = np.zeros((len(departments), len(NODE_SEQUENCE)))

    # 填充数据
    for specimen in specimens:
        dept = specimen.specimen.department
        if not dept or dept not in departments:
            continue

        dept_idx = departments.index(dept)

        for node_id in NODE_SEQUENCE:
            node_idx = NODE_SEQUENCE.index(node_id)
            node_events = specimen.specimen.get_node_events(node_id)

            if len(node_events) >= 2:
                arrival = node_events[0].timestamp
                departure = node_events[1].timestamp
                duration = (departure - arrival).total_seconds() / 60

                heatmap_data[dept_idx, node_idx] += duration
                count_data[dept_idx, node_idx] += 1

    # 计算平均值
    with np.errstate(divide="ignore", invalid="ignore"):
        avg_data = np.where(count_data > 0, heatmap_data / count_data, 0)

    # 创建图形
    fig, ax = plt.subplots(figsize=figsize)

    # 绘制热力图
    im = ax.imshow(avg_data, cmap="YlOrRd", aspect="auto")

    # 设置坐标轴
    ax.set_xticks(range(len(NODE_SEQUENCE)))
    ax.set_xticklabels(
        [NODE_ID_TO_NAME.get(nid, nid) for nid in NODE_SEQUENCE],
        rotation=45,
        ha="right",
        fontsize=9,
    )

    ax.set_yticks(range(len(departments)))
    ax.set_yticklabels(departments, fontsize=9)

    # 在每个格子里标注数值
    for i in range(len(departments)):
        for j in range(len(NODE_SEQUENCE)):
            value = avg_data[i, j]
            count = int(count_data[i, j])
            if count > 0:
                text_color = "white" if value > avg_data.max() / 2 else "black"
                ax.text(
                    j,
                    i,
                    f"{value:.0f}\n({count})",
                    ha="center",
                    va="center",
                    fontsize=7,
                    color=text_color,
                )

    # 颜色条
    cbar = plt.colorbar(im, ax=ax, shrink=0.8)
    cbar.set_label("平均等待时间（分钟）", fontsize=10)

    # 标题
    ax.set_title(title, fontsize=14, fontweight="bold", pad=10)
    ax.set_xlabel("流程节点", fontsize=10)
    ax.set_ylabel("送检科室", fontsize=10)

    plt.tight_layout()

    # 保存
    if output_path:
        fig.savefig(output_path, dpi=150, bbox_inches="tight")

    return fig
