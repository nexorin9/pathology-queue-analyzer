"""
HTML 甘特图报告

生成自包含 HTML 文件的甘特图报告（可交互：hover 显示详情），集成所有图表
"""

import json
from typing import Optional
from datetime import datetime

from ..models import Specimen
from ..analyzer import QueueAnalyzer
from ..constants import NODE_ID_TO_NAME, NODE_SEQUENCE


def generate_html_report(
    specimens: list[Specimen],
    output_path: str = "report.html",
    title: str = "病理标本流转分析报告",
) -> None:
    """
    生成自包含 HTML 甘特图报告

    Args:
        specimens: 标本列表
        output_path: 输出文件路径
        title: 报告标题
    """
    # 节点颜色映射
    node_colors = {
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

    # 构建标本数据
    specimen_data = []
    for s in specimens[:50]:  # 限制50个标本
        events = []
        for e in s.events:
            events.append({
                "node_id": e.node_id,
                "node_name": NODE_ID_TO_NAME.get(e.node_id, e.node_id),
                "timestamp": e.timestamp.isoformat(),
                "event_type": e.event_type,
                "color": node_colors.get(e.node_id, "#888888"),
            })

        specimen_data.append({
            "id": s.specimen_id,
            "department": s.department,
            "collection_time": s.collection_time.isoformat() if s.collection_time else "",
            "report_time": s.report_time.isoformat() if s.report_time else "",
            "duration": s.get_duration_minutes(),
            "events": events,
        })

    # 计算统计数据
    total_specimens = len(specimens)
    violation_count = 0
    durations = []
    for s in specimens:
        if s.report_time and s.collection_time:
            durations.append((s.report_time - s.collection_time).total_seconds() / 60)

    avg_duration = sum(durations) / len(durations) if durations else 0
    max_duration = max(durations) if durations else 0
    min_duration = min(durations) if durations else 0

    # 生成 HTML
    html_content = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: "Microsoft YaHei", "SimHei", Arial, sans-serif;
            background: #f5f5f5;
            color: #333;
            line-height: 1.6;
        }}
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            padding: 20px;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 20px;
            text-align: center;
        }}
        .header h1 {{
            font-size: 28px;
            margin-bottom: 10px;
        }}
        .header p {{
            opacity: 0.9;
        }}
        .summary {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-bottom: 20px;
        }}
        .summary-card {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .summary-card h3 {{
            font-size: 14px;
            color: #666;
            margin-bottom: 8px;
        }}
        .summary-card .value {{
            font-size: 28px;
            font-weight: bold;
            color: #333;
        }}
        .section {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            margin-bottom: 20px;
        }}
        .section h2 {{
            font-size: 18px;
            color: #333;
            margin-bottom: 15px;
            padding-bottom: 10px;
            border-bottom: 2px solid #667eea;
        }}
        .gantt-container {{
            overflow-x: auto;
        }}
        .gantt-row {{
            display: flex;
            align-items: center;
            height: 30px;
            margin: 5px 0;
            font-size: 12px;
        }}
        .gantt-label {{
            width: 120px;
            flex-shrink: 0;
            font-weight: bold;
            color: #555;
        }}
        .gantt-bar-container {{
            flex: 1;
            height: 24px;
            position: relative;
            background: #f0f0f0;
            border-radius: 4px;
        }}
        .gantt-bar {{
            position: absolute;
            height: 100%;
            border-radius: 4px;
            cursor: pointer;
            transition: opacity 0.2s;
        }}
        .gantt-bar:hover {{
            opacity: 0.8;
        }}
        .gantt-tooltip {{
            position: absolute;
            background: rgba(0,0,0,0.8);
            color: white;
            padding: 8px 12px;
            border-radius: 4px;
            font-size: 12px;
            pointer-events: none;
            z-index: 100;
            white-space: nowrap;
        }}
        .legend {{
            display: flex;
            flex-wrap: wrap;
            gap: 15px;
            margin-top: 15px;
        }}
        .legend-item {{
            display: flex;
            align-items: center;
            gap: 5px;
            font-size: 12px;
        }}
        .legend-color {{
            width: 16px;
            height: 16px;
            border-radius: 3px;
        }}
        .node-stats {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 15px;
        }}
        .node-stat {{
            background: #f8f9fa;
            padding: 15px;
            border-radius: 6px;
            border-left: 4px solid #667eea;
        }}
        .node-stat h4 {{
            font-size: 14px;
            color: #555;
            margin-bottom: 8px;
        }}
        .node-stat .stat {{
            font-size: 20px;
            font-weight: bold;
            color: #333;
        }}
        .node-stat .unit {{
            font-size: 12px;
            color: #888;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 13px;
        }}
        th, td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #eee;
        }}
        th {{
            background: #f8f9fa;
            font-weight: bold;
            color: #555;
        }}
        tr:hover {{
            background: #f5f5f5;
        }}
        .violation {{
            color: #e74c3c;
            font-weight: bold;
        }}
        .footer {{
            text-align: center;
            color: #888;
            font-size: 12px;
            margin-top: 20px;
            padding: 20px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>{title}</h1>
            <p>生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>

        <div class="summary">
            <div class="summary-card">
                <h3>总标本数</h3>
                <div class="value">{total_specimens}</div>
            </div>
            <div class="summary-card">
                <h3>平均时长</h3>
                <div class="value">{avg_duration:.0f} <span class="unit">分钟</span></div>
            </div>
            <div class="summary-card">
                <h3>最长时长</h3>
                <div class="value">{max_duration:.0f} <span class="unit">分钟</span></div>
            </div>
            <div class="summary-card">
                <h3>最短时长</h3>
                <div class="value">{min_duration:.0f} <span class="unit">分钟</span></div>
            </div>
        </div>

        <div class="section">
            <h2>标本流转甘特图</h2>
            <div class="gantt-container">
                <div class="legend">
                    {"".join(f'<div class="legend-item"><div class="legend-color" style="background:{node_colors[nid]}"></div>{NODE_ID_TO_NAME.get(nid, nid)}</div>' for nid in NODE_SEQUENCE)}
                </div>
            </div>
            <div id="gantt-chart" style="margin-top: 20px;"></div>
        </div>

        <div class="section">
            <h2>节点统计</h2>
            <div id="node-stats"></div>
        </div>

        <div class="section">
            <h2>超时标本台账</h2>
            <table id="violation-table">
                <thead>
                    <tr>
                        <th>序号</th>
                        <th>标本ID</th>
                        <th>科室</th>
                        <th>采集时间</th>
                        <th>报告时间</th>
                        <th>总时长</th>
                    </tr>
                </thead>
                <tbody id="violation-tbody">
                </tbody>
            </table>
        </div>
    </div>

    <script>
        // 标本数据
        const specimenData = {json.dumps(specimen_data, ensure_ascii=False)};

        // 节点信息
        const nodeNames = {json.dumps({nid: NODE_ID_TO_NAME.get(nid, nid) for nid in NODE_SEQUENCE}, ensure_ascii=False)};
        const nodeColors = {json.dumps(node_colors, ensure_ascii=False)};

        // 渲染甘特图
        function renderGantt() {{
            const container = document.getElementById('gantt-chart');
            if (!specimenData.length) {{
                container.innerHTML = '<p style="text-align:center;color:#888;">无标本数据</p>';
                return;
            }}

            let html = '';
            specimenData.forEach((specimen, idx) => {{
                html += `<div class="gantt-row">`;
                html += `<div class="gantt-label">${{specimen.id.slice(-8)}}</div>`;
                html += `<div class="gantt-bar-container">`;

                // 计算时间范围
                const startTime = new Date(specimen.collection_time);
                const endTime = new Date(specimen.report_time);
                const totalMs = endTime - startTime;
                const scale = 100 / totalMs;

                specimen.events.forEach(event => {{
                    if (event.event_type === 'departure') return;
                    const nodeEvents = specimen.events.filter(e => e.node_id === event.node_id);
                    if (nodeEvents.length < 2) return;

                    const arrival = new Date(nodeEvents[0].timestamp);
                    const departure = new Date(nodeEvents[1].timestamp);
                    const left = (arrival - startTime) * scale;
                    const width = (departure - arrival) * scale;

                    if (width > 0) {{
                        html += `<div class="gantt-bar"
                            style="left:${{left}}%;width:${{width}}%;background:${{event.color}}"
                            data-specimen="${{specimen.id}}"
                            data-node="${{event.node_name}}"
                            data-arrival="${{arrival.toLocaleString()}}"
                            data-departure="${{departure.toLocaleString()}}"
                            data-duration="${{((departure-arrival)/60000).toFixed(1)}}分钟">
                        </div>`;
                    }}
                }});

                html += `</div></div>`;
            }});

            container.innerHTML = html;

            // 添加 tooltip
            document.querySelectorAll('.gantt-bar').forEach(bar => {{
                bar.addEventListener('mouseenter', (e) => {{
                    const tooltip = document.createElement('div');
                    tooltip.className = 'gantt-tooltip';
                    tooltip.innerHTML = `
                        <strong>${{bar.dataset.node}}</strong><br>
                        标本: ${{bar.dataset.specimen}}<br>
                        开始: ${{bar.dataset.arrival}}<br>
                        结束: ${{bar.dataset.departure}}<br>
                        时长: ${{bar.dataset.duration}}
                    `;
                    document.body.appendChild(tooltip);

                    bar.addEventListener('mousemove', (e) => {{
                        tooltip.style.left = (e.pageX + 10) + 'px';
                        tooltip.style.top = (e.pageY + 10) + 'px';
                    }});
                }});

                bar.addEventListener('mouseleave', () => {{
                    document.querySelectorAll('.gantt-tooltip').forEach(t => t.remove());
                }});
            }});
        }}

        // 渲染超时标本表格
        function renderViolationTable() {{
            const tbody = document.getElementById('violation-tbody');
            const violations = specimenData.filter(s => s.duration > 1440); // 超过24小时

            if (!violations.length) {{
                tbody.innerHTML = '<tr><td colspan="6" style="text-align:center;color:#888;">无超时标本</td></tr>';
                return;
            }}

            tbody.innerHTML = violations.map((v, idx) => `
                <tr>
                    <td>${{idx + 1}}</td>
                    <td>${{v.id}}</td>
                    <td>${{v.department}}</td>
                    <td>${{new Date(v.collection_time).toLocaleString()}}</td>
                    <td>${{new Date(v.report_time).toLocaleString()}}</td>
                    <td class="violation">${{v.duration.toFixed(0)}} 分钟</td>
                </tr>
            `).join('');
        }}

        // 初始化
        document.addEventListener('DOMContentLoaded', () => {{
            renderGantt();
            renderViolationTable();
        }});
    </script>
</body>
</html>"""

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_content)
