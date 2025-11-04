# 快速入门：使用baostock替换akshare数据获取

## 1. 安装与配置

### 1.1 安装依赖

首先，确保安装了baostock库：

```bash
pip install baostock==0.8.9
```

### 1.2 更新requirements.txt

确保项目的requirements.txt文件中包含baostock依赖：

```
baostock==0.8.9
pandas>=1.0.0
numpy>=1.19.0
```

## 2. 基本使用方法

### 2.1 初始化数据源

```python
from astock_data_mining.data_source import StockDataSource

# 创建数据源实例（默认使用baostock）
data_source = StockDataSource(api_type='baostock')
```

### 2.2 获取分钟级数据

#### 2.2.1 获取5分钟线数据

```python
# 获取sh.600000的5分钟线数据
stock_data = data_source.get_minute_data(
    code='sh.600000',
    frequency='5min',
    start_date='2024-11-01',
    end_date='2024-11-02'
)
print(stock_data.head())
```

#### 2.2.2 获取15分钟线数据

```python
# 获取sz.000001的15分钟线数据
stock_data = data_source.get_minute_data(
    code='sz.000001',
    frequency='15min',
    start_date='2024-11-01',
    end_date='2024-11-02'
)
print(stock_data.head())
```

#### 2.2.3 获取30分钟线数据

```python
# 获取sh.600000的30分钟线数据
stock_data = data_source.get_minute_data(
    code='sh.600000',
    frequency='30min',
    start_date='2024-11-01',
    end_date='2024-11-02'
)
print(stock_data.head())
```

#### 2.2.4 获取60分钟线数据

```python
# 获取sz.000001的60分钟线数据
stock_data = data_source.get_minute_data(
    code='sz.000001',
    frequency='60min',
    start_date='2024-11-01',
    end_date='2024-11-02'
)
print(stock_data.head())
```

## 3. 配置高级选项

### 3.1 自定义数据源配置

```python
from astock_data_mining.config import DataSourceConfig

# 创建自定义配置
config = DataSourceConfig(
    api_type='baostock',
    timeout=60,
    retry_count=5,
    retry_delay=3,
    adjustflag=1,  # 后复权
    cache_enabled=True,
    cache_ttl=600
)

# 使用自定义配置初始化数据源
data_source = StockDataSource(config=config)
```

### 3.2 图表显示配置

```python
from astock_data_mining.config import ChartSettings

# 创建图表设置
chart_settings = ChartSettings(
    chart_width=1200,
    chart_height=700,
    margin_bottom=100,
    font_size=14,
    rotate_labels=True,
    label_rotation=30,
    max_ticks=8
)

# 应用图表设置到可视化组件
from astock_data_mining.visualization import StockChart

chart = StockChart(settings=chart_settings)
chart.plot(stock_data)
```

## 4. 错误处理与重试

### 4.1 捕获和处理异常

```python
try:
    stock_data = data_source.get_minute_data(
        code='sh.600000',
        frequency='5min',
        start_date='2024-11-01',
        end_date='2024-11-02'
    )
except Exception as e:
    print(f"获取数据失败: {str(e)}")
    # 执行错误处理逻辑
```

### 4.2 检查数据有效性

```python
if stock_data is not None and not stock_data.empty:
    print(f"成功获取{len(stock_data)}条数据")
else:
    print("未获取到数据或数据为空")
```

## 5. 数据格式说明

获取的数据为pandas DataFrame格式，包含以下字段：

| 字段名 | 类型 | 说明 |
|--------|------|------|
| `datetime` | datetime | 数据时间戳 |
| `code` | string | 股票代码 |
| `open` | float | 开盘价 |
| `high` | float | 最高价 |
| `low` | float | 最低价 |
| `close` | float | 收盘价 |
| `volume` | int | 成交量 |
| `amount` | float | 成交额 |
| `adjustflag` | int | 复权状态 |
| `frequency` | string | 数据频率 |
| `source` | string | 数据来源 |

## 6. 示例：绘制K线图

```python
import matplotlib.pyplot as plt
import mplfinance as mpf

# 准备K线图数据
k_data = stock_data.set_index('datetime')
k_data = k_data[['open', 'high', 'low', 'close', 'volume']]

# 绘制K线图
mpf.plot(
    k_data,
    type='candle',
    volume=True,
    title=f'{stock_data["code"].iloc[0]} {stock_data["frequency"].iloc[0]} K线图',
    figsize=(12, 7)
)
plt.show()
```

## 7. 常见问题解答

### 7.1 如何切换回akshare数据源？

```python
data_source = StockDataSource(api_type='akshare')
```

### 7.2 如何选择不同的复权类型？

```python
# 1: 后复权, 2: 前复权, 3: 不复权
config = DataSourceConfig(adjustflag=1)
data_source = StockDataSource(config=config)
```

### 7.3 如何处理API调用超时？

增加timeout参数的值：

```python
config = DataSourceConfig(timeout=120)  # 设置为120秒
data_source = StockDataSource(config=config)
```

### 7.4 如何优化图表显示？

调整ChartSettings中的参数，特别是图表大小和边距：

```python
chart_settings = ChartSettings(
    chart_width=1400,
    chart_height=800,
    margin_bottom=120,
    margin_left=100
)
```