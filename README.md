# 工业多类型数据智能生成模拟器原型

这是一个轻量级模拟器框架，用于支撑“工业多类型数据智能生成技术研究与应用”的前期技术验证和原型演示。

当前版本重点不是训练大模型，而是先搭出可运行的工程骨架：

- 支持装备制造、能源电力、生产调度 3 类典型工业场景。
- 支持时序、图像、文本日志、结构化表格 4 类模拟数据。
- 支持正常状态和异常状态数据生成。
- 支持基础质量评估报告。
- 支持数据包导出，便于后续扩展为行业级数据集。

## 环境准备

```powershell
uv sync
```

## 运行示例

```powershell
uv run industrial-sim generate --config configs/demo.yaml --output outputs/demo
```

运行后会在 `outputs/demo` 下生成：

- `time_series.csv`：设备/场景时序数据
- `structured.csv`：结构化工艺或业务数据
- `event_logs.jsonl`：告警、巡检、工单类文本日志
- `images/`：工业缺陷模拟图片
- `quality_report.json`：基础质量评估报告
- `manifest.json`：数据包清单

## 项目结构

```text
.
├── configs/
│   └── demo.yaml
├── src/
│   └── industrial_data_simulator/
│       ├── cli.py
│       ├── config.py
│       ├── engine.py
│       ├── exporters.py
│       ├── evaluators.py
│       ├── models.py
│       └── generators/
│           ├── image.py
│           ├── structured.py
│           ├── text.py
│           └── time_series.py
└── README.md
```

## 后续可扩展方向

- 接入真实工业样本，做真实数据与生成数据匹配度评估。
- 增加 GAN、VAE、Diffusion、TimeGAN 等模型接口。
- 增加工业机理约束规则库。
- 增加 Web/API 服务，形成可操作的模拟器平台。
- 扩展行业数据包标准和元数据规范。

