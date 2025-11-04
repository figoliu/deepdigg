# 股票数据模型

import re
from typing import Optional, Dict, Any
from datetime import datetime
import pandas as pd


class StockData:
    """
    股票数据模型
    表示从baostock API获取的股票分钟数据
    """
    
    def __init__(self, datetime: datetime, code: str, open: float, high: float, 
                 low: float, close: float, volume: int, amount: float, 
                 adjustflag: int, frequency: str, source: str = 'baostock'):
        """
        初始化股票数据对象
        
        参数:
            datetime (datetime): 数据时间戳
            code (str): 股票代码（如sh.600000）
            open (float): 开盘价
            high (float): 最高价
            low (float): 最低价
            close (float): 收盘价
            volume (int): 成交量
            amount (float): 成交额
            adjustflag (int): 复权状态
            frequency (str): 数据频率（5min, 15min等）
            source (str): 数据来源（baostock）
        
        异常:
            ValueError: 当参数值不符合约束条件时抛出
        """
        # 参数验证
        self._validate_params(datetime, code, open, high, low, close, 
                             volume, amount, adjustflag, frequency, source)
        
        # 设置属性
        self.datetime = datetime
        self.code = code
        self.open = open
        self.high = high
        self.low = low
        self.close = close
        self.volume = volume
        self.amount = amount
        self.adjustflag = adjustflag
        self.frequency = frequency
        self.source = source
    
    def _validate_params(self, datetime: datetime, code: str, open: float, high: float, 
                        low: float, close: float, volume: int, amount: float, 
                        adjustflag: int, frequency: str, source: str) -> None:
        """
        验证参数的有效性
        
        参数:
            同__init__
            
        异常:
            ValueError: 参数无效时抛出
        """
        # 验证datetime
        if datetime is None:
            raise ValueError("datetime不能为空")
        if not isinstance(datetime, datetime):
            raise ValueError("datetime必须是datetime类型")
        
        # 验证code
        if not isinstance(code, str) or not code:
            raise ValueError("code必须是非空字符串")
        if not re.match(r'^sh\.\d{6}$|^sz\.\d{6}$', code):
            raise ValueError("code必须符合sh.xxx或sz.xxx格式")
        
        # 验证价格字段
        price_fields = {'open': open, 'high': high, 'low': low, 'close': close}
        for field_name, value in price_fields.items():
            if not isinstance(value, (int, float)):
                raise ValueError(f"{field_name}必须是数字类型")
            if value < 0:
                raise ValueError(f"{field_name}必须为非负数")
        
        # 验证high >= low
        if high < low:
            raise ValueError("high不能小于low")
        
        # 验证open, close在[low, high]范围内
        if not (low <= open <= high):
            raise ValueError("open必须在[low, high]范围内")
        if not (low <= close <= high):
            raise ValueError("close必须在[low, high]范围内")
        
        # 验证volume
        if not isinstance(volume, int):
            raise ValueError("volume必须是整数类型")
        if volume < 0:
            raise ValueError("volume必须为非负整数")
        
        # 验证amount
        if not isinstance(amount, (int, float)):
            raise ValueError("amount必须是数字类型")
        if amount < 0:
            raise ValueError("amount必须为非负数")
        
        # 验证adjustflag
        if adjustflag not in [1, 2, 3]:
            raise ValueError("adjustflag必须为1、2或3")
        
        # 验证frequency
        valid_frequencies = ['5min', '15min', '30min', '60min', 'daily']
        if frequency not in valid_frequencies:
            raise ValueError(f"frequency必须为以下之一: {', '.join(valid_frequencies)}")
        
        # 验证source
        if source != 'baostock':
            raise ValueError("source必须为'baostock'")
    
    def to_dict(self) -> Dict[str, Any]:
        """
        将对象转换为字典
        
        返回:
            dict: 包含所有属性的字典
        """
        return {
            'datetime': self.datetime,
            'code': self.code,
            'open': self.open,
            'high': self.high,
            'low': self.low,
            'close': self.close,
            'volume': self.volume,
            'amount': self.amount,
            'adjustflag': self.adjustflag,
            'frequency': self.frequency,
            'source': self.source
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'StockData':
        """
        从字典创建StockData对象
        
        参数:
            data (dict): 包含股票数据的字典
            
        返回:
            StockData: 股票数据对象
        """
        # 确保datetime是datetime类型
        if isinstance(data['datetime'], str):
            data['datetime'] = datetime.fromisoformat(data['datetime'])
        
        return cls(**data)
    
    @classmethod
    def from_baostock_row(cls, row: pd.Series, frequency: str) -> 'StockData':
        """
        从baostock返回的一行数据创建StockData对象
        
        参数:
            row (pd.Series): baostock数据的一行
            frequency (str): 数据频率
            
        返回:
            StockData: 股票数据对象
        """
        # 合并date和time为datetime
        datetime_str = f"{row['date']} {row['time']}"
        dt = datetime.strptime(datetime_str, '%Y-%m-%d %H:%M:%S')
        
        return cls(
            datetime=dt,
            code=row['code'],
            open=float(row['open']),
            high=float(row['high']),
            low=float(row['low']),
            close=float(row['close']),
            volume=int(float(row['volume'])),
            amount=float(row['amount']),
            adjustflag=int(row['adjustflag']),
            frequency=frequency,
            source='baostock'
        )
    
    def __repr__(self) -> str:
        """
        返回对象的字符串表示
        """
        return (
            f"StockData(datetime={self.datetime}, code={self.code}, "
            f"open={self.open}, high={self.high}, low={self.low}, "
            f"close={self.close}, volume={self.volume}, amount={self.amount}, "
            f"frequency={self.frequency})"
        )
    
    def __eq__(self, other) -> bool:
        """
        判断两个StockData对象是否相等
        """
        if not isinstance(other, StockData):
            return False
        
        return self.to_dict() == other.to_dict()


def convert_baostock_dataframe(df: pd.DataFrame, frequency: str) -> pd.DataFrame:
    """
    将baostock返回的DataFrame转换为标准格式
    
    参数:
        df (pd.DataFrame): baostock原始数据
        frequency (str): 数据频率
        
    返回:
        pd.DataFrame: 转换后的DataFrame
    """
    if df.empty:
        return df
    
    # 创建副本以避免修改原始数据
    result_df = df.copy()
    
    # 合并date和time为datetime
    result_df['datetime'] = pd.to_datetime(
        result_df['date'] + ' ' + result_df['time'], 
        format='%Y-%m-%d %H:%M:%S'
    )
    
    # 将数值字段转换为正确的数据类型
    numeric_fields = ['open', 'high', 'low', 'close', 'amount']
    for field in numeric_fields:
        result_df[field] = pd.to_numeric(result_df[field], errors='coerce')
    
    result_df['volume'] = pd.to_numeric(result_df['volume'], errors='coerce').astype('Int64')
    result_df['adjustflag'] = pd.to_numeric(result_df['adjustflag'], errors='coerce').astype('Int64')
    
    # 设置datetime为索引
    result_df.set_index('datetime', inplace=True)
    
    # 重排序列
    columns_order = ['code', 'open', 'high', 'low', 'close', 'volume', 'amount', 'adjustflag', 'frequency', 'source']
    result_df = result_df.reindex(columns=columns_order)
    
    return result_df