"""
控制台彩色表格输出

使用 ANSI 转义序列实现控制台彩色表格输出，显示超时标本台账
"""

from typing import Optional

from ..analyzer import SLAViolation


# ANSI 颜色码
class Colors:
    """ANSI 颜色码"""

    RESET = "\033[0m"
    BOLD = "\033[1m"
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"


def print_ledger_table(
    violations: list[SLAViolation],
    output_path: Optional[str] = None,
    max_rows: int = 50,
) -> None:
    """
    打印超时标本台账表格

    Args:
        violations: SLA 违规记录列表
        output_path: 输出文件路径，None 则打印到控制台
        max_rows: 最多显示的行数
    """
    if not violations:
        message = f"{Colors.GREEN}✓ 无超时标本{Colors.RESET}"
        if output_path:
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(message + "\n")
        else:
            print(message)
        return

    # 限制行数
    display_violations = violations[:max_rows]

    # 构建表格字符串
    lines = []

    # 标题
    lines.append(f"{Colors.BOLD}{Colors.CYAN}{'=' * 90}{Colors.RESET}")
    lines.append(f"{Colors.BOLD}{Colors.CYAN}病理标本超时台账{Colors.RESET}")
    lines.append(f"{Colors.BOLD}{Colors.CYAN}{'=' * 90}{Colors.RESET}")
    lines.append("")

    # 表头
    header = (
        f"{Colors.BOLD}"
        f"{'序号':<6}"
        f"{'标本ID':<16}"
        f"{'节点':<10}"
        f"{'阈值(分钟)':<12}"
        f"{'实际(分钟)':<12}"
        f"{'超时(分钟)':<12}"
        f"{'类型':<8}"
        f"{Colors.RESET}"
    )
    lines.append(header)
    lines.append(f"{Colors.BOLD}{'-' * 90}{Colors.RESET}")

    # 数据行
    for idx, v in enumerate(display_violations, 1):
        excess = v.actual_minutes - v.threshold_minutes
        violation_type_str = "节点" if v.violation_type == "node" else "全流程"

        # 根据超时程度选择颜色
        if excess > 60:
            row_color = Colors.RED
        elif excess > 30:
            row_color = Colors.YELLOW
        else:
            row_color = Colors.WHITE

        row = (
            f"{row_color}"
            f"{idx:<6}"
            f"{v.specimen_id:<16}"
            f"{v.node_name:<10}"
            f"{v.threshold_minutes:<12.0f}"
            f"{v.actual_minutes:<12.1f}"
            f"{excess:<12.1f}"
            f"{violation_type_str:<8}"
            f"{Colors.RESET}"
        )
        lines.append(row)

    # 尾部
    lines.append(f"{Colors.BOLD}{'-' * 90}{Colors.RESET}")
    lines.append(
        f"{Colors.BOLD}共 {len(violations)} 条超时记录"
        f"{'（仅显示前 ' + str(max_rows) + ' 条）' if len(violations) > max_rows else ''}"
        f"{Colors.RESET}"
    )
    lines.append("")

    # 汇总信息
    total_excess = sum(v.actual_minutes - v.threshold_minutes for v in violations)
    avg_excess = total_excess / len(violations) if violations else 0

    lines.append(f"{Colors.BOLD}{Colors.MAGENTA}汇总统计：{Colors.RESET}")
    lines.append(f"  {Colors.CYAN}超时总数：{Colors.RESET}{Colors.YELLOW}{len(violations)}{Colors.RESET}")
    lines.append(f"  {Colors.CYAN}平均超时：{Colors.RESET}{Colors.YELLOW}{avg_excess:.1f} 分钟{Colors.RESET}")
    lines.append(f"  {Colors.CYAN}最大超时：{Colors.RESET}{Colors.RED}{max(v.actual_minutes - v.threshold_minutes for v in violations):.1f} 分钟{Colors.RESET}")
    lines.append("")
    lines.append(f"{Colors.BOLD}{Colors.CYAN}{'=' * 90}{Colors.RESET}")

    # 输出
    output = "\n".join(lines)
    if output_path:
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(output)
    else:
        print(output)


def print_summary_table(
    total_specimens: int,
    violation_count: int,
    avg_duration: float,
    max_duration: float,
) -> None:
    """
    打印汇总统计表格

    Args:
        total_specimens: 总标本数
        violation_count: 超时标本数
        avg_duration: 平均总时长（分钟）
        max_duration: 最大总时长（分钟）
    """
    violation_rate = violation_count / total_specimens * 100 if total_specimens > 0 else 0

    lines = []
    lines.append(f"{Colors.BOLD}{Colors.CYAN}{'=' * 60}{Colors.RESET}")
    lines.append(f"{Colors.BOLD}{Colors.CYAN}病理标本流转统计汇总{Colors.RESET}")
    lines.append(f"{Colors.BOLD}{Colors.CYAN}{'=' * 60}{Colors.RESET}")
    lines.append("")
    lines.append(f"  {Colors.CYAN}总标本数：{Colors.RESET}{Colors.GREEN}{total_specimens}{Colors.RESET}")
    lines.append(f"  {Colors.CYAN}超时标本：{Colors.RESET}{Colors.YELLOW}{violation_count}{Colors.RESET} ({Colors.YELLOW}{violation_rate:.1f}%{Colors.RESET})")
    lines.append(f"  {Colors.CYAN}平均时长：{Colors.RESET}{avg_duration:.1f} 分钟")
    lines.append(f"  {Colors.CYAN}最大时长：{Colors.RESET}{Colors.RED}{max_duration:.1f} 分钟{Colors.RESET}")
    lines.append("")
    lines.append(f"{Colors.BOLD}{Colors.CYAN}{'=' * 60}{Colors.RESET}")

    print("\n".join(lines))
