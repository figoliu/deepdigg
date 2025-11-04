# 数据模型设计：A股分时数据挖掘桌面应用

## 1. 核心实体

### 1.1 股票数据 (StockData)

**描述**：代表从AKShare获取的单支股票的分时数据，是应用的核心数据对象。

**字段定义**：

| 字段名 | 类型 | 说明 | 约束 |
|-------|-----|------|-----|
| `stock_code` | str | 股票代码，如"sh600000" | 必填，唯一 |
| `stock_name` | str | 股票名称 | 必填 |
| `timestamp` | datetime | 数据获取时间 | 必填 |
| `period` | str | 时间周期（1分钟、5分钟等） | 必填，枚举值 |
| `data_points` | List[DataPoint] | 分时数据点列表 | 必填 |
| `source` | str | 数据来源（AKShare版本） | 必填 |

### 1.2 数据点 (DataPoint)

**描述**：表示单个时间点的股票数据，是构成分时数据的基本单位。

**字段定义**：

| 字段名 | 类型 | 说明 | 约束 |
|-------|-----|------|-----|
| `time` | datetime | 数据点时间 | 必填 |
| `open` | float | 开盘价 | 必填，非负数 |
| `close` | float | 收盘价 | 必填，非负数 |
| `high` | float | 最高价 | 必填，非负数 |
| `low` | float | 最低价 | 必填，非负数 |
| `volume` | int | 成交量 | 必填，非负数 |
| `amount` | float | 成交额 | 必填，非负数 |

### 1.3 分析结果 (AnalysisResult)

**描述**：表示对股票数据的深度分析结果，包括市场表现评估、模式识别等内容。

**字段定义**：

| 字段名 | 类型 | 说明 | 约束 |
|-------|-----|------|-----|
| `analysis_id` | str | 分析结果唯一标识 | 必填，唯一 |
| `stock_code` | str | 分析的股票代码 | 必填 |
| `analysis_time` | datetime | 分析执行时间 | 必填 |
| `analysis_type` | str | 分析类型（基础、深度、对比等） | 必填 |
| `content` | str | 分析内容文本 | 必填 |
| `confidence` | float | 分析置信度（0-1） | 可选，默认0.8 |
| `key_points` | List[str] | 分析要点列表 | 可选，默认空列表 |
| `charts` | List[str] | 相关图表数据引用 | 可选，默认空列表 |

### 1.4 用户配置 (UserConfig)

**描述**：存储用户的偏好设置和应用配置信息。

**字段定义**：

| 字段名 | 类型 | 说明 | 约束 |
|-------|-----|------|-----|
| `config_id` | str | 配置ID | 必填，唯一 |
| `theme` | str | 界面主题（dark/light） | 必填，默认"dark" |
| `default_period` | str | 默认时间周期 | 必填，默认"1分钟" |
| `favorite_stocks` | List[str] | 收藏股票代码列表 | 可选，默认空列表 |
| `auto_refresh` | bool | 是否自动刷新数据 | 必填，默认True |
| `refresh_interval` | int | 自动刷新间隔（秒） | 必填，默认300 |
| `api_keys` | Dict[str, str] | API密钥配置（加密存储） | 可选，默认空字典 |
| `last_updated` | datetime | 最后更新时间 | 必填 |

### 1.5 历史记录 (HistoryRecord)

**描述**：记录用户的查询和分析历史，便于快速访问之前的结果。

**字段定义**：

| 字段名 | 类型 | 说明 | 约束 |
|-------|-----|------|-----|
| `record_id` | str | 记录ID | 必填，唯一 |
| `stock_code` | str | 查询的股票代码 | 必填 |
| `record_type` | str | 记录类型（查询/分析） | 必填 |
| `timestamp` | datetime | 记录创建时间 | 必填 |
| `result_reference` | str | 结果引用（可能是analysis_id或数据缓存键） | 可选 |
| `metadata` | Dict[str, Any] | 附加元数据 | 可选，默认空字典 |

## 2. 数据关系

```
UserConfig
   |
   └─── favorite_stocks ─── StockData

StockData ──── analysis ──── AnalysisResult

User ──── creates ──── HistoryRecord ──── references ──── StockData/AnalysisResult
```

## 3. 数据验证规则

### 3.1 股票数据验证
- 股票代码必须符合A股代码格式（sh/sz前缀+6位数字）
- 价格数据必须为非负数
- 成交量和成交额必须为非负数
- 数据点时间必须按升序排列
- 数据点之间的时间间隔必须一致

### 3.2 分析结果验证
- 分析内容长度必须大于0
- 置信度必须在0-1之间
- 分析ID必须唯一

### 3.3 用户配置验证
- 主题设置必须为预定义的值
- 时间周期必须为支持的选项
- 刷新间隔必须为正整数
- API密钥必须经过加密处理

### 3.4 历史记录验证
- 记录ID必须唯一
- 时间戳必须有效
- 记录类型必须为预定义的值

## 4. 数据存储格式

### 4.1 内存数据结构
- 使用Pandas DataFrame存储股票分时数据，便于高效处理和分析
- 使用Python字典存储配置和分析结果
- 使用列表存储数据点和历史记录

### 4.2 持久化格式
- 用户配置：JSON文件，路径：`~/.astock_data_mining/config.json`
- 历史记录：JSON文件，路径：`~/.astock_data_mining/history.json`
- 缓存数据：按股票代码和时间周期组织的JSON文件，路径：`~/.astock_data_mining/cache/{stock_code}/{period}.json`
- API密钥：加密存储在配置文件中，使用本地密钥加密

## 5. 状态转换

### 5.1 股票数据状态
- **原始状态**：从API获取的原始数据
- **处理状态**：经过清洗、标准化后的数据
- **缓存状态**：存储在本地的数据
- **过期状态**：超出缓存有效期的数据

### 5.2 分析结果状态
- **进行中**：分析正在执行，流式输出部分结果
- **完成**：分析已完成，包含完整结果
- **错误**：分析过程中出现错误

## 6. 数据访问接口

### 6.1 数据获取接口
```python
class StockDataService:
    async def get_stock_minute_data(stock_code: str, period: str) -> StockData:
        """获取股票分时数据"""
        
    async def get_stock_basic_info(stock_code: str) -> Dict[str, Any]:
        """获取股票基本信息"""
        
    def cache_data(stock_data: StockData) -> bool:
        """缓存股票数据"""
        
    def get_cached_data(stock_code: str, period: str) -> Optional[StockData]:
        """获取缓存的股票数据"""
```

### 6.2 分析接口
```python
class AnalysisService:
    async def analyze_stock(stock_data: StockData, analysis_type: str) -> AsyncGenerator[str, None]:
        """分析股票数据，流式返回结果"""
        
    def save_analysis_result(result: AnalysisResult) -> bool:
        """保存分析结果"""
        
    def get_analysis_result(analysis_id: str) -> Optional[AnalysisResult]:
        """获取分析结果"""
```

### 6.3 配置管理接口
```python
class ConfigService:
    def load_config() -> UserConfig:
        """加载用户配置"""
        
    def save_config(config: UserConfig) -> bool:
        """保存用户配置"""
        
    def update_config_field(field_name: str, value: Any) -> bool:
        """更新配置字段"""
        
    def set_api_key(service_name: str, api_key: str) -> bool:
        """设置API密钥"""
        
    def get_api_key(service_name: str) -> Optional[str]:
        """获取API密钥"""
```

### 6.4 历史记录接口
```python
class HistoryService:
    def add_record(record: HistoryRecord) -> bool:
        """添加历史记录"""
        
    def get_history(limit: int = 50) -> List[HistoryRecord]:
        """获取历史记录"""
        
    def clear_history() -> bool:
        """清空历史记录"""
        
    def get_stock_history(stock_code: str, limit: int = 20) -> List[HistoryRecord]:
        """获取特定股票的历史记录"""
```

## 7. 性能考虑

- 实现LRU缓存策略，限制缓存数据量
- 对历史记录实现分页加载，避免一次性加载大量数据
- 配置文件采用异步读写，避免阻塞UI线程
- 数据序列化和反序列化使用高效的JSON库
- 对频繁访问的数据实现内存缓存