# AStock Data Mining

<div align="center">
  <p>一个专注于A股数据获取、处理和分析的Python工具包</p>
</div>

## 📋 项目概述

AStock Data Mining 是一个全面的A股数据处理工具，提供统一的接口获取、处理和分析中国股市数据。该项目旨在简化A股数据的获取流程，为数据分析、策略研究和量化交易提供基础支持。

## ✨ 核心特性

- **多数据源支持**：内置Baostock数据源，无需注册即可免费获取A股历史数据
- **丰富的数据类型**：支持日线、分钟级和股票基本信息等多种数据类型
- **统一的数据格式**：所有数据源返回标准化的数据结构，便于后续处理
- **灵活的配置系统**：支持通过配置文件、环境变量和代码方式进行配置
- **智能重试机制**：API调用失败时自动重试，支持指数退避策略
- **参数验证**：完善的参数检查，确保数据获取的准确性
- **友好的接口设计**：提供简洁易用的API，支持上下文管理器使用方式

![alt text](image.png)
## 🛠️ 项目结构

```
astock_data_mining/
├── data_source/       # 数据源模块
│   ├── base.py        # 抽象基类定义
│   └── baostock_source.py  # Baostock数据源实现
├── config/            # 配置模块
│   └── settings.py    # 配置类和设置管理
├── models/            # 数据模型
│   └── stock_data.py  # 股票数据模型定义
├── data/              # 数据服务层
│   └── stock_service.py  # 股票服务接口
├── ui/                # 用户界面组件
│   ├── main_window.py    # 主窗口实现
│   ├── chart_widget.py   # 图表组件
│   └── settings_dialog.py # 设置对话框
├── utils/             # 工具函数
│   ├── config_manager.py # 配置管理器
│   └── logger.py         # 日志工具
└── visualization/     # 可视化模块
```

## 📦 安装指南

### 环境要求
- Python 3.7 或更高版本
- 依赖包：pandas, baostock, pyyaml, matplotlib, PyQt5

### 安装步骤

1. 克隆项目到本地
```bash
git clone https://github.com/your-username/astock-data-mining.git
cd astock-data-mining
```

2. 安装依赖包
```bash
pip install -r requirements.txt
```

3. 运行应用程序
```bash
python run_app.py  # Windows系统可直接运行run_app.ps1
```

## 🚀 快速开始

### 1. 使用Baostock数据源获取日线数据

```python
from astock_data_mining.data_source.baostock_source import BaostockSource

# 使用上下文管理器自动处理连接和断开
with BaostockSource() as source:
    # 获取上证指数最近的日线数据
    df = source.get_daily_data(
        code='sh.000001',       # 上证指数
        start_date='2023-01-01',
        end_date='2023-12-31',
        adjustflag='2'  # 前复权
    )
    print("获取的数据样例：")
    print(df.head())
```

### 2. 使用StockService批量获取多只股票数据

```python
from astock_data_mining.data.stock_service import get_stock_service

# 获取股票服务实例
stock_service = get_stock_service()

try:
    # 批量获取多只股票的日线数据
    stock_codes = ['sh.000001', 'sz.000001', 'sh.600519']  # 上证指数、平安银行、贵州茅台
    results = stock_service.batch_get_daily_data(
        stock_codes=stock_codes,
        start_date='2023-01-01',
        end_date='2023-12-31'
    )
    
    # 处理每只股票的数据
    for code, df in results.items():
        print(f"股票代码: {code}")
        print(f"数据量: {len(df)} 条记录")
        print(f"最新收盘价: {df['close'].iloc[-1]}")
        print("-" * 50)
finally:
    # 确保关闭服务
    stock_service.close()
```

### 3. 获取分钟级数据

```python
from astock_data_mining.data_source.baostock_source import BaostockSource

with BaostockSource() as source:
    # 获取贵州茅台的5分钟K线数据
    df = source.get_minute_data(
        code='sh.600519',
        start_date='2023-06-01',
        end_date='2023-06-30',
        frequency='5'
    )
    print("5分钟K线数据样例：")
    print(df.head())
```

## ⚙️ 配置管理

### 通过配置文件配置

创建或编辑 `config.yaml` 文件：

```yaml
api_type: "baostock"
timeout: 30
retry_count: 3
retry_delay: 2
adjustflag: 2  # 前复权
cache_enabled: true
cache_ttl: 600
```

### 通过环境变量配置

支持以下环境变量：
- `ASTOCK_API_TYPE`: 数据源类型
- `ASTOCK_TIMEOUT`: 请求超时时间（秒）
- `ASTOCK_RETRY_COUNT`: 最大重试次数
- `ASTOCK_RETRY_DELAY`: 重试间隔（秒）
- `ASTOCK_ADJUSTFLAG`: 复权类型

### 通过代码自定义配置

```python
from astock_data_mining.config.settings import DataSourceConfig
from astock_data_mining.data_source.baostock_source import BaostockSource

# 创建自定义配置
config = DataSourceConfig(
    api_type='baostock',
    timeout=60,          # 增加超时时间
    retry_count=5,       # 增加重试次数
    retry_delay=3,       # 增加重试间隔
    adjustflag=2,        # 前复权
    cache_enabled=True,  # 启用缓存
    cache_ttl=1800       # 缓存时间延长至30分钟
)

# 使用自定义配置初始化数据源
source = BaostockSource(config=config)
```

## 📊 数据模型

所有数据获取方法返回标准化的Pandas DataFrame，包含以下关键字段：

- `datetime`: 交易日期/时间（索引）
- `code`: 股票代码
- `open`: 开盘价
- `high`: 最高价
- `low`: 最低价
- `close`: 收盘价
- `volume`: 成交量
- `amount`: 成交额

根据不同的数据类型和数据源，可能会包含其他字段。

## 🔧 高级功能

### 1. 异常处理

```python
from astock_data_mining.data_source.baostock_source import BaostockSource
from astock_data_mining.data_source.exceptions import DataSourceError

try:
    with BaostockSource() as source:
        df = source.get_daily_data(
            code='sh.000001',
            start_date='2023-01-01',
            end_date='2023-12-31'
        )
except DataSourceError as e:
    print(f"数据源错误: {e}")
except Exception as e:
    print(f"发生其他错误: {e}")
```

### 2. 使用缓存机制

启用缓存后，重复请求相同数据会直接从缓存获取，提高效率并减少API调用次数。

```python
from astock_data_mining.config.settings import DataSourceConfig
from astock_data_mining.data_source.baostock_source import BaostockSource

# 启用缓存并设置缓存时间
config = DataSourceConfig(
    cache_enabled=True,
    cache_ttl=3600  # 缓存1小时
)

source = BaostockSource(config=config)
# 第一次请求会调用API
df1 = source.get_daily_data('sh.000001', '2023-01-01', '2023-01-10')
# 第二次相同请求会使用缓存
df2 = source.get_daily_data('sh.000001', '2023-01-01', '2023-01-10')
```

## 📁 示例代码

项目包含多个示例代码，位于 `examples/` 目录：

- `baostock_example.py`: Baostock数据源的基本使用示例
- `batch_processing.py`: 批量数据处理示例
- `visualization_example.py`: 数据可视化示例

## 🛠️ 开发指南

### 添加新的数据源

1. 创建一个继承自 `StockDataSource` 的新类
2. 实现必要的方法：
   - `connect()`: 建立连接
   - `disconnect()`: 断开连接
   - `get_minute_data()`: 获取分钟级数据
   - `get_daily_data()`: 获取日线数据
3. 确保返回标准化的数据格式

```python
from astock_data_mining.data_source.base import StockDataSource
from astock_data_mining.config.settings import DataSourceConfig
import pandas as pd

class NewStockDataSource(StockDataSource):
    def __init__(self, config: DataSourceConfig = None):
        super().__init__(config)
        # 初始化特定于新数据源的属性
    
    def connect(self):
        # 实现连接逻辑
        pass
    
    def disconnect(self):
        # 实现断开连接逻辑
        pass
    
    def get_daily_data(self, code, start_date, end_date, adjustflag='2'):
        # 实现获取日线数据的逻辑
        # 确保返回标准化的DataFrame
        pass
    
    def get_minute_data(self, code, start_date, end_date, frequency='5'):
        # 实现获取分钟数据的逻辑
        # 确保返回标准化的DataFrame
        pass
```

## ⚠️ 注意事项

1. 本工具包仅供学习和研究使用，不构成任何投资建议
2. 股票数据仅供参考，实际投资需以官方数据为准
3. 请遵守各数据源的使用条款和限制
4. 部分数据源可能有访问频率限制，请合理使用API

## 📄 许可证

本项目采用 [MIT License](LICENSE) 开源许可。

## 🤝 贡献指南

我们欢迎社区贡献！如果您有任何想法或建议，请：

1. Fork 项目
2. 创建您的特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交您的更改 (`git commit -m 'Add some amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 开启一个 Pull Request

## 📬 联系方式

如有问题或建议，请通过以下方式联系我们：

- Issues: [GitHub Issues](https://github.com/your-username/astock-data-mining/issues)

---

> 免责声明：本工具获取的股票数据仅供参考，不构成投资建议。投资有风险，入市需谨慎。