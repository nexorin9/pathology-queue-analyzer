"""
病理标本流转常量定义

定义 9 个流程节点及其默认服务时间分布参数、工作时段配置
"""

# 病理标本流转的 9 个节点定义
# (node_id, name, service_time_dist, service_time_params, work_hours, capacity)
PROCESS_NODES = [
    {
        "node_id": "C001",
        "name": "采集",
        "service_time_dist": "exponential",
        "service_time_params": (5.0, 2.0),  # mean=5min, exponential lambda=1/5
        "work_hours": ("08:00", "17:00"),
        "capacity": 3,
    },
    {
        "node_id": "C002",
        "name": "运输",
        "service_time_dist": "normal",
        "service_time_params": (15.0, 5.0),  # mean=15min, std=5min
        "work_hours": ("08:00", "17:00"),
        "capacity": 5,
    },
    {
        "node_id": "C003",
        "name": "固定",
        "service_time_dist": "normal",
        "service_time_params": (480.0, 60.0),  # mean=480min(8h), std=60min
        "work_hours": ("08:00", "17:00"),
        "capacity": 20,
    },
    {
        "node_id": "C004",
        "name": "脱水",
        "service_time_dist": "normal",
        "service_time_params": (360.0, 45.0),  # mean=360min(6h), std=45min
        "work_hours": ("08:00", "17:00"),
        "capacity": 15,
    },
    {
        "node_id": "C005",
        "name": "包埋",
        "service_time_dist": "normal",
        "service_time_params": (30.0, 10.0),  # mean=30min, std=10min
        "work_hours": ("08:00", "17:00"),
        "capacity": 4,
    },
    {
        "node_id": "C006",
        "name": "切片",
        "service_time_dist": "normal",
        "service_time_params": (45.0, 15.0),  # mean=45min, std=15min
        "work_hours": ("08:00", "17:00"),
        "capacity": 6,
    },
    {
        "node_id": "C007",
        "name": "染色",
        "service_time_dist": "normal",
        "service_time_params": (60.0, 12.0),  # mean=60min, std=12min
        "work_hours": ("08:00", "17:00"),
        "capacity": 8,
    },
    {
        "node_id": "C008",
        "name": "阅片",
        "service_time_dist": "normal",
        "service_time_params": (120.0, 40.0),  # mean=120min(2h), std=40min
        "work_hours": ("08:00", "17:00"),
        "capacity": 10,
    },
    {
        "node_id": "C009",
        "name": "报告",
        "service_time_dist": "normal",
        "service_time_params": (30.0, 10.0),  # mean=30min, std=10min
        "work_hours": ("08:00", "17:00"),
        "capacity": 5,
    },
]

# 节点 ID 到名称的映射
NODE_ID_TO_NAME = {node["node_id"]: node["name"] for node in PROCESS_NODES}

# 节点名称到 ID 的映射
NODE_NAME_TO_ID = {node["name"]: node["node_id"] for node in PROCESS_NODES}

# 节点顺序列表（从采集到报告）
NODE_SEQUENCE = [node["node_id"] for node in PROCESS_NODES]

# 默认工作时段配置
WORK_HOURS = {
    "weekday": ("08:00", "17:00"),  # 工作日 8:00-17:00
    "weekend": None,  # 周末不处理常规标本
    "holiday": None,  # 节假日不处理
}

# SLA 时间阈值配置（分钟）
# 各节点最大允许停留时间，超过视为超时
SLA_THRESHOLDS = {
    "C001": 60,   # 采集：60min
    "C002": 45,   # 运输：45min
    "C003": 720,  # 固定：12h（允许过夜）
    "C004": 540,  # 脱水：9h（允许过夜）
    "C005": 90,   # 包埋：90min
    "C006": 120,  # 切片：2h
    "C007": 150,  # 染色：2.5h
    "C008": 300,  # 阅片：5h
    "C009": 120,  # 报告：2h
}

# 整体报告 SLA（从采集到报告的总时间）
TOTAL_SLA_THRESHOLD_MINUTES = 1440  # 24 小时

# 节点默认服务时间参数（用于快速配置）
# 格式：(分布类型, (参数1, 参数2))
SERVICE_TIME_PARAMS = {
    "C001": ("exponential", (5.0,)),  # 采集：指数分布，均值5min
    "C002": ("normal", (15.0, 5.0)),  # 运输：正态分布，均值15min，标准差5min
    "C003": ("normal", (480.0, 60.0)),  # 固定：正态分布，均值8h，标准差1h
    "C004": ("normal", (360.0, 45.0)),  # 脱水：正态分布，均值6h，标准差45min
    "C005": ("normal", (30.0, 10.0)),  # 包埋：正态分布，均值30min，标准差10min
    "C006": ("normal", (45.0, 15.0)),  # 切片：正态分布，均值45min，标准差15min
    "C007": ("normal", (60.0, 12.0)),  # 染色：正态分布，均值60min，标准差12min
    "C008": ("normal", (120.0, 40.0)),  # 阅片：正态分布，均值2h，标准差40min
    "C009": ("normal", (30.0, 10.0)),  # 报告：正态分布，均值30min，标准差10min
}
