"""
瓶颈识别分析

基于 WIP 和平均等待时间识别最拥塞的节点，输出瓶颈排名
"""

from typing import Optional

from .node_stats import NodeStatistics, NodeStatisticsCalculator


def identify_bottlenecks(
    node_stats: dict[str, NodeStatistics],
    top_n: int = 3,
    sort_by: str = "avg_residence_time",
) -> list[NodeStatistics]:
    """
    识别瓶颈节点

    Args:
        node_stats: {节点ID: 节点统计} 的字典
        top_n: 返回前 N 个最拥塞的节点
        sort_by: 排序依据，可选 "avg_residence_time", "avg_wip", "total_specimens"

    Returns:
        按拥塞程度排序的节点列表（最拥塞的在前）
    """
    if sort_by not in ("avg_residence_time", "avg_wip", "total_specimens"):
        raise ValueError(
            f"sort_by must be one of 'avg_residence_time', 'avg_wip', 'total_specimens'"
        )

    # 转换为列表并排序
    sorted_nodes = sorted(
        node_stats.values(),
        key=lambda x: getattr(x, sort_by) if getattr(x, sort_by) else 0,
        reverse=True,
    )

    return sorted_nodes[:top_n]


def get_bottleneck_report(
    node_stats: dict[str, NodeStatistics],
    top_n: int = 3,
) -> str:
    """
    生成瓶颈分析报告

    Args:
        node_stats: {节点ID: 节点统计} 的字典
        top_n: 返回前 N 个最拥塞的节点

    Returns:
        格式化的报告字符串
    """
    bottlenecks = identify_bottlenecks(node_stats, top_n=top_n)

    lines = [
        "=" * 60,
        "瓶颈节点分析报告",
        "=" * 60,
        "",
        f"识别出 {len(bottlenecks)} 个主要瓶颈节点：",
        "",
    ]

    for i, node in enumerate(bottlenecks, 1):
        lines.append(f"【第 {i} 名】{node.node_name}（{node.node_id}）")
        lines.append(f"  - 处理标本数: {node.total_specimens}")
        lines.append(f"  - 平均停留时间: {node.avg_residence_time:.2f} 分钟")
        lines.append(f"  - 最大停留时间: {node.max_residence_time:.2f} 分钟")
        lines.append(f"  - 平均 WIP: {node.avg_wip:.2f}")
        lines.append(f"  - 服务率: {node.service_rate:.2f} 标本/小时")
        lines.append("")

    # 添加建议
    lines.append("-" * 60)
    lines.append("优化建议：")
    lines.append("")

    for i, node in enumerate(bottlenecks, 1):
        if node.avg_residence_time > 120:  # 超过2小时
            lines.append(
                f"  {i}. {node.node_name}：平均停留时间过长，建议增加资源或优化流程"
            )
        elif node.avg_wip > 5:
            lines.append(
                f"  {i}. {node.node_name}：WIP 过高，建议增加并行处理能力"
            )

    lines.append("")
    lines.append("=" * 60)

    return "\n".join(lines)
