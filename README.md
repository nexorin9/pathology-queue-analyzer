# PathologyQueueAnalyzer - 病理标本流转排队分析器

## 项目简介

将病理标本从采集到出报告的全流程建模为多级排队网络，用模拟数据计算各环节平均等待时间（WIP）和瓶颈，输出病理标本流转台账，标识超时环节。

## 功能特性

- **多级排队网络建模**：覆盖病理标本流转的 9 个节点（采集→运输→固定→脱水→包埋→切片→染色→阅片→报告）
- **工作时段约束**：考虑 8:00-17:00 工作时段及周末紧急标本处理
- **瓶颈识别**：基于 WIP 和平均等待时间识别最拥塞节点
- **SLA 超时检测**：可配置各节点 SLA 阈值，标记超时标本
- **多维可视化**：甘特图、热力图、瓶颈柱状图、HTML 交互报告
- **科室维度聚合**：按送检科室统计标本数量、平均总时长、超时率
- **CLI 工具**：支持命令行参数配置模拟天数、标本数、输出格式

## 技术栈

- Python 3.8+
- matplotlib（可视化）
- numpy（数值计算）
- pandas（数据处理）

## 目录结构

```
pathology-queue-analyzer/
├── src/
│   ├── models/          # 数据模型
│   ├── simulator/       # 模拟器
│   ├── analyzer/        # 分析器
│   ├── visualizers/     # 可视化
│   └── reporter/        # 报告生成
├── config/              # 配置文件
├── data/                # 数据目录
├── tests/               # 测试
├── .gitignore
├── README.md
└── buymeacoffee.png
```

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 运行模拟

```bash
python main.py --days 3 --specimens 100 --output ./output --format html
```

### 命令行参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| --days | 模拟天数 | 3 |
| --specimens | 标本数量 | 100 |
| --output | 输出目录 | ./output |
| --format | 输出格式（console/png/html/csv） | html |

## 输出示例

模拟完成后生成：
- `gantt.png`：标本时间轴甘特图
- `heatmap.png`：科室×节点等待时间热力图
- `bottleneck.png`：瓶颈排名柱状图
- `report.html`：完整 HTML 交互报告
- `ledger.json`：超时标本台账

## 项目背景

病理标本流转是医院检验科的重要流程，涉及多个环节的协调配合。本工具通过排队论建模，帮助医院管理者识别流程瓶颈、优化资源配置、提升标本流转效率。

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
