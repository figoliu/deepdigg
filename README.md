# AStock Data Mining

一个专注于A股数据获取、处理和分析的Python工具包。

## 项目简介

AStock Data Mining 提供了一套完整的接口，用于获取A股市场的各类数据，包括：
- 日线数据
- 分钟级数据
- 股票基本信息

当前支持的数据源：
- Baostock（无需注册，可免费获取A股历史数据）

## 项目结构

```
astock_data_mining/
├── data_source/       # 数据源模块
│   ├── base.py        # 抽象基类
│   └── baostock_source.py  # Baostock数据源实现
├── config/            # 配置模块
│   └── settings.py    # 配置管理
├── models/            # 数据模型
│   └── stock_data.py  # 股票数据模型
├── data/              # 数据服务层
│   └── stock_service.py  # 股票服务
└── visualization/     # 可视化模块
```

## 安装

### 环境要求
- Python 3.7+
- 依赖包：pandas, baostock, pyyaml

### 安装步骤

1. 克隆项目
```bash
git clone <repository-url>
cd deepdigg
```

2. 安装依赖
```bash
pip install -r requirements.txt
```

## 快速开始

### 1. 使用Baostock数据源获取日线数据

```python
from astock_data_mining.data_source.baostock_source import BaostockSource

# 使用上下文管理器
with BaostockSource() as source:
    # 获取上证指数最近30天的日线数据
    df = source.get_daily_data(
        code='sh.000001',
        start_date='2023-01-01',
        end_date='2023-12-31'
    )
    print(df.head())
```

### 2. 使用StockService批量获取数据

```python
from astock_data_mining.data.stock_service import get_stock_service

# 获取服务实例
stock_service = get_stock_service()

# 批量获取多只股票数据
stock_codes = ['sh.000001', 'sz.000001', 'sh.600519']
results = stock_service.batch_get_daily_data(
    stock_codes=stock_codes,
    start_date='2023-01-01',
    end_date='2023-12-31'
)

# 处理结果
for code, df in results.items():
    print(f"股票代码: {code}, 数据量: {len(df)}")

# 关闭服务
stock_service.close()
```

## 配置管理

### 配置文件

创建 `config.yaml` 文件：

```yaml
api_type: "baostock"
timeout: 30
retry_count: 3
retry_delay: 2
adjustflag: 2  # 前复权
cache_enabled: true
cache_ttl: 600
```

### 环境变量

支持通过环境变量配置：
- `API_TYPE`: 数据源类型
- `TIMEOUT`: 请求超时时间
- `RETRY_COUNT`: 重试次数
- `RETRY_DELAY`: 重试间隔

### 自定义配置

```python
from astock_data_mining.config.settings import DataSourceConfig
from astock_data_mining.data_source.baostock_source import BaostockSource

# 创建自定义配置
config = DataSourceConfig(
    api_type='baostock',
    timeout=60,
    retry_count=5,
    retry_delay=3,
    adjustflag=2,
    cache_enabled=True,
    cache_ttl=600
)

# 使用配置创建数据源
source = BaostockSource(config=config)
```

## 数据模型

数据获取后返回标准化的DataFrame，包含以下字段：
- `datetime`: 交易日期/时间
- `code`: 股票代码
- `open`: 开盘价
- `high`: 最高价
- `low`: 最低价
- `close`: 收盘价
- `volume`: 成交量
- `amount`: 成交额

## 高级功能

### 重试机制

内置重试机制，当API调用失败时会自动重试，支持指数退避策略。

### 参数验证

所有数据获取方法都有完善的参数验证，确保传入的参数符合要求。

## 示例

查看 `examples/` 目录下的示例代码：
- `baostock_example.py`: Baostock数据源使用示例

## 开发说明

### 添加新数据源

1. 继承 `StockDataSource` 抽象基类
2. 实现必要的方法：`connect()`, `disconnect()`, `get_minute_data()`, `get_daily_data()`
3. 确保返回标准化的数据格式

## 注意事项

- 本工具包仅供学习和研究使用，不构成任何投资建议
- 股票数据仅供参考，实际投资需以官方数据为准

## 许可证

MIT License

## 贡献指南

欢迎提交Issue和Pull Request！