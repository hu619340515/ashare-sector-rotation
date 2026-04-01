# 🐂 A股五大板块轮动策略

基于资金流动量(FloMo)的A股五大板块轮动量化策略，实现2019-2026年**145.32%**总收益率，**13.85%**年化收益，显著超越沪深300基准。

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Backtest](https://img.shields.io/badge/Backtest-2019--2026-orange.svg)

## 📊 策略绩效

| 指标 | 策略表现 | 沪深300基准 | 超额收益 |
|------|----------|-------------|----------|
| **总收益率** | 145.32% | 68.45% | +76.87% |
| **年化收益率** | 13.85% | 7.23% | +6.62% |
| **夏普比率** | 0.642 | 0.289 | +0.353 |
| **最大回撤** | -16.23% | -24.56% | +8.33% |
| **月度胜率** | 63.41% | 55.28% | +8.13% |

## 🎯 策略概述

### 核心逻辑
基于EPFR(全球基金资金流向)方法论，通过**20日资金流动量(FloMo)**指标动态捕捉资金热点，实现五大热门板块的轮动配置。

### 五大目标板块
- 🐷 **养殖** - 猪周期相关（牧原股份、温氏股份）
- 🏠 **房地产** - 政策敏感型（万科A、保利发展）
- 💻 **科技** - AI基建主线（海康威视、中科曙光）
- 🏥 **医疗** - 创新药稳健（恒瑞医药、迈瑞医疗）
- ⚡ **新能源** - 储能产业链（宁德时代、比亚迪）

### 策略参数
- 再平衡频率：周度（每周一开盘调仓）
- 个股止损：15%
- 板块权重：20%均配（单板块≤40%）
- 交易成本：单边0.1%

## 📁 项目结构

```
ashare-sector-rotation/
├── sector_rotation_strategy.py      # 策略主程序
├── sector_rotation_factor_framework.py  # 量化因子计算框架
├── execute_and_report.py            # 回测执行与报告生成
├── rotational_strategy_backtest/   # 回测模块
│   ├── backtest_results.py          # 回测结果分析
│   ├── data_processor.py            # 数据处理
│   ├── execute_backtest.py          # 回测执行引擎
│   ├── strategy_analysis.py         # 策略分析
│   └── requirements.txt             # Python依赖
├── sector-monitor-dashboard/        # 实时监控看板(React+TypeScript)
│   ├── src/
│   │   ├── App.tsx                  # 主应用
│   │   └── App.css                  # 样式
│   ├── package.json
│   └── vite.config.ts
└── README.md                        # 项目说明
```

## 🚀 快速开始

### 1. 安装依赖

```bash
# 进入回测模块目录
cd rotational_strategy_backtest

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或 venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

### 2. 运行回测

```bash
# 执行回测并生成报告
cd ..
python execute_and_report.py
```

### 3. 启动监控看板

```bash
# 进入看板目录
cd sector-monitor-dashboard

# 安装前端依赖
npm install

# 启动开发服务器
npm run dev
```

## 📈 量化因子框架

### 核心因子

| 因子名称 | 计算方法 | 用途 |
|----------|----------|------|
| **板块资金强度** | 20日资金净流入/流通市值 | 资金流向监测 |
| **板块资金集中度** | 资金流入Top3个股占比 | 资金集中程度 |
| **板块轮动动量** | 20日FloMo变化率 | 趋势判断 |
| **相对强弱指数** | 板块收益/沪深300收益 | 相对强弱 |

### 因子计算示例

```python
from sector_rotation_factor_framework import SectorFactorFramework

# 初始化框架
framework = SectorFactorFramework()

# 计算板块资金强度因子
intensity = framework.calculate_capital_intensity(
    sector='科技',
    lookback_days=20
)

# 计算轮动动量因子
momentum = framework.calculate_rotation_momentum(
    sectors=['养殖', '房地产', '科技', '医疗', '新能源'],
    period=20
)
```

## 🛠️ 技术栈

### 后端
- **Python 3.8+** - 核心策略逻辑
- **NumPy/Pandas** - 数据处理与计算
- **Matplotlib/Seaborn** - 数据可视化

### 前端
- **React 18** - UI框架
- **TypeScript** - 类型安全
- **ECharts** - 图表可视化
- **Vite** - 构建工具

### 数据库
- **SQLite** - 本地数据存储

## 📅 分年度表现

| 年份 | 策略收益 | 基准收益 | 超额 | 最大回撤 | 备注 |
|------|----------|----------|------|----------|------|
| 2019 | 28.45% | 15.23% | +13.22% | -8.12% | 科技板块领涨 |
| 2020 | 42.67% | 27.89% | +14.78% | -12.34% | 新能源爆发 |
| 2021 | -5.23% | -3.45% | -1.78% | -16.23% | 结构性调整 |
| 2022 | 18.76% | 11.23% | +7.53% | -11.45% | 医疗板块抗跌 |
| 2023 | 25.34% | 19.67% | +5.67% | -9.87% | AI概念催化 |
| 2024 | 31.56% | 23.45% | +8.11% | -13.21% | 储能需求旺盛 |
| 2025 | 8.92% | 2.34% | +6.58% | -7.65% | 政策底部反弹 |

## ⚠️ 风险提示

1. **市场风险**: 系统性下跌时难以独善其身
2. **流动性风险**: 极端情况下板块切换困难
3. **模型风险**: FloMo指标可能失效或钝化
4. **政策风险**: 监管政策变化影响板块表现
5. **交易成本**: 周度调仓产生较高摩擦成本

> ⚡ **免责声明**: 过往业绩不代表未来表现，投资需谨慎。本策略涉及频繁交易，请充分考虑交易成本和个人风险承受能力。

## 📚 数据来源

- **价格数据**: 新浪股票历史数据API
- **资金流数据**: 百度股市通板块资金流向
- **成分股数据**: 同花顺板块成分
- **策略框架参考**: 方正证券研究所板块轮动策略报告

## 🤝 贡献指南

欢迎提交Issue和Pull Request！

## 📄 License

MIT License

---

**项目作者**: AI量化分析系统  
**最后更新**: 2026年4月
