# PathologyQueueAnalyzer - Pathology Specimen Flow Queue Analyzer

## Project Overview

Models the entire process of pathology specimens from collection to report issuance as a multi-stage queueing network, uses simulation data to calculate average wait times (WIP) and bottlenecks at each stage, outputs pathology specimen flow ledgers, and marks overdue stages.

## Features

- **Multi-stage Queueing Network Modeling**: Covers 9 nodes in pathology specimen flow (Collection → Transport → Fixation → Dehydration → Embedding → Sectioning → Staining → Reading → Report)
- **Working Hours Constraints**: Considers 8:00-17:00 working hours and weekend emergency specimen handling
- **Bottleneck Identification**: Identifies the most congested nodes based on WIP and average wait times
- **SLA Overdue Detection**: Configurable SLA thresholds for each node, marking overdue specimens
- **Multi-dimensional Visualization**: Gantt charts, heatmaps, bottleneck bar charts, HTML interactive reports
- **Department-level Aggregation**: Statistics by submitting department: specimen count, average total duration, overdue rate
- **CLI Tool**: Supports command-line arguments to configure simulation days, specimen count, output format

## Tech Stack

- Python 3.8+
- matplotlib (visualization)
- numpy (numerical computation)
- pandas (data processing)

## Directory Structure

```
pathology-queue-analyzer/
├── src/
│   ├── models/          # Data models
│   ├── simulator/       # Simulator
│   ├── analyzer/        # Analyzer
│   ├── visualizers/    # Visualizers
│   └── reporter/        # Report generator
├── config/              # Configuration files
├── data/                # Data directory
├── tests/               # Tests
├── .gitignore
├── README.md
└── buymeacoffee.png
```

## Quick Start

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run Simulation

```bash
python main.py --days 3 --specimens 100 --output ./output --format html
```

### Command-line Arguments

| Parameter | Description | Default |
|-----------|-------------|---------|
| --days | Number of simulation days | 3 |
| --specimens | Number of specimens | 100 |
| --output | Output directory | ./output |
| --format | Output format (console/png/html/csv) | html |

## Output Examples

After simulation completes, generates:
- `gantt.png`: Specimen timeline Gantt chart
- `heatmap.png`: Department × Node wait time heatmap
- `bottleneck.png`: Bottleneck ranking bar chart
- `report.html`: Complete HTML interactive report
- `ledger.json`: Overdue specimen ledger

## Project Background

Pathology specimen flow is an important process in hospital laboratories, involving coordination across multiple stages. This tool uses queueing theory modeling to help hospital administrators identify process bottlenecks, optimize resource allocation, and improve specimen flow efficiency.
