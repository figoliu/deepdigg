# 数据模型文档：使用baostock替换akshare数据获取

## 1. 核心数据实体

### 1.1 StockData

**描述**: 表示从baostock API获取的股票分钟数据

**字段定义**:

| 字段名 | 类型 | 说明 | 来源 |
|--------|------|------|------|
| `datetime` | datetime | 数据时间戳（合并date和time） | 从baostock的date和time字段合并 |
| `code` | string | 股票代码（如sh.600000） | baostock直接提供 |
| `open` | float | 开盘价 | baostock直接提供 |
| `high` | float | 最高价 | baostock直接提供 |
| `low` | float | 最低价 | baostock直接提供 |
| `close` | float | 收盘价 | baostock直接提供 |
| `volume` | int | 成交量 | baostock直接提供 |
| `amount` | float | 成交额 | baostock直接提供 |
| `adjustflag` | int | 复权状态 | baostock直接提供 |
| `frequency` | string | 数据频率（5min, 15min等） | 根据API调用参数设置 |
| `source` | string | 数据来源（baostock） | 固定值 |

**约束条件**:
- datetime不能为空
- code必须符合sh.xxx或sz.xxx格式
- open, high, low, close必须为非负数
- volume必须为非负整数
- amount必须为非负数

### 1.2 DataSourceConfig

**描述**: 表示数据源配置信息

**字段定义**:

| 字段名 | 类型 | 说明 | 默认值 |
|--------|------|------|--------|
| `api_type` | string | API类型（baostock或akshare） | baostock |
| `timeout` | int | API请求超时时间（秒） | 30 |
| `retry_count` | int | 请求失败重试次数 | 3 |
| `retry_delay` | int | 重试间隔（秒） | 2 |
| `adjustflag` | int | 复权类型（1:后复权, 2:前复权, 3:不复权） | 3 |
| `cache_enabled` | bool | 是否启用缓存 | true |
| `cache_ttl` | int | 缓存有效期（秒） | 300 |

**约束条件**:
- timeout必须大于0
- retry_count必须在0-10之间
- retry_delay必须大于0
- adjustflag必须为1、2或3

### 1.3 ChartSettings

**描述**: 表示图表显示设置

**字段定义**:

| 字段名 | 类型 | 说明 | 默认值 |
|--------|------|------|--------|
| `chart_width` | int | 图表宽度（像素） | 1000 |
| `chart_height` | int | 图表高度（像素） | 600 |
| `margin_top` | int | 上边距（像素） | 50 |
| `margin_bottom` | int | 下边距（像素） | 80 |
| `margin_left` | int | 左边距（像素） | 80 |
| `margin_right` | int | 右边距（像素） | 50 |
| `font_size` | int | 坐标文字大小（像素） | 12 |
| `rotate_labels` | bool | 是否旋转X轴标签 | true |
| `label_rotation` | int | X轴标签旋转角度 | 45 |
| `max_ticks` | int | 坐标轴最大刻度数量 | 10 |

**约束条件**:
- 所有尺寸相关字段必须为正数
- font_size必须在8-24之间
- label_rotation必须在0-90之间
- max_ticks必须在5-20之间

## 2. 数据转换流程

### 2.1 baostock数据到StockData的转换

1. 调用baostock的`query_history_k_data_plus()`获取原始数据
2. 将返回的DataFrame中的字段转换为正确的数据类型
3. 合并`date`和`time`字段为`datetime`字段
4. 映射字段名称以保持与现有系统的兼容性
5. 添加`frequency`和`source`字段
6. 应用数据验证和约束检查

### 2.2 配置转换

1. 从配置文件读取数据源配置
2. 验证配置值是否符合约束条件
3. 创建DataSourceConfig实例
4. 将配置应用到数据获取服务

## 3. 数据关系

### 3.1 实体关系图

```
+----------------+      1      +----------------+
| DataSourceConfig|------------| StockData     |
+----------------+      n      +----------------+
         |                            |
         |                            |
         v                            v
+----------------+            +----------------+
| ChartSettings  |            | DataCache     |
+----------------+
```

### 3.2 关系说明
- 一个DataSourceConfig可以配置多个StockData实例的获取
- ChartSettings独立配置图表显示，不直接与StockData关联
- StockData可以被缓存到DataCache中以提高性能

## 4. 数据验证规则

### 4.1 完整性验证
- 确保所有必需字段都有值
- 确保数据的时间顺序正确
- 确保每个时间点只有一条记录

### 4.2 合理性验证
- 检查价格字段是否在合理范围内
- 检查成交量是否为非负数
- 检查成交额是否为非负数

### 4.3 一致性验证
- 确保最高价不小于开盘价和收盘价
- 确保最低价不大于开盘价和收盘价
- 确保收盘价在最高价和最低价之间

## 5. 数据缓存策略

### 5.1 缓存键设计
使用以下组合作为缓存键：
- 股票代码
- 数据频率
- 日期范围
- 复权类型

### 5.2 缓存失效机制
- 基于时间的失效（TTL）
- 当新数据可用时强制刷新
- 配置变更时清除相关缓存