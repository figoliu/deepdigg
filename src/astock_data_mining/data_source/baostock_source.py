# Baostock数据源实现

import time
import logging
import pandas as pd
from typing import Optional, Dict, Any
import baostock as bs
from astock_data_mining.data_source.base import StockDataSource
from astock_data_mining.config.settings import DataSourceConfig, load_config
from astock_data_mining.models.stock_data import convert_baostock_dataframe

# 设置日志
logger = logging.getLogger(__name__)


class BaostockSource(StockDataSource):
    """
    Baostock数据源实现类
    """
    
    def __init__(self, config: Optional[DataSourceConfig] = None, config_path: Optional[str] = None):
        """
        初始化Baostock数据源
        
        参数:
            config: 数据源配置
            config_path: 配置文件路径
        """
        if config is None:
            config = load_config(config_path)
        super().__init__(api_type='baostock', config=config)
        self.is_connected = False
        self.session_id = None
        self.logger = logging.getLogger(__name__)
    
    def connect(self):
        """
        连接到Baostock API
        """
        if not self.is_connected:
            result = bs.login()
            if result.error_code != '0':
                self.logger.error(f"Baostock登录失败: {result.error_msg}")
                raise ConnectionError(f"Baostock登录失败: {result.error_msg}")
            self.is_connected = True
            # 安全地获取session_id，如果不存在则设置为None
            try:
                self.session_id = getattr(result, 'session_id', None)
                if self.session_id:
                    self.logger.info(f"Baostock登录成功，会话ID: {self.session_id}")
                else:
                    self.logger.info("Baostock登录成功")
            except Exception as e:
                self.logger.warning(f"无法获取会话ID，但登录成功: {e}")
                self.session_id = None
        return self.is_connected
    
    def disconnect(self):
        """
        断开与Baostock API的连接
        """
        if self.is_connected:
            result = bs.logout()
            if result.error_code != '0':
                self.logger.warning(f"Baostock登出失败: {result.error_msg}")
            else:
                self.logger.info("Baostock登出成功")
            self.is_connected = False
            self.session_id = None
        return not self.is_connected
    
    def get_minute_data(self, code, start_date, end_date, frequency='5', adjustflag=None):
        """
        获取分钟级数据
        
        参数:
            code: 股票代码
            start_date: 开始日期时间，格式为YYYYMMDDHHMMSSsss（交易所行情时间格式）
            end_date: 结束日期时间，格式为YYYYMMDDHHMMSSsss（交易所行情时间格式）
            frequency: 数据频率，默认为5分钟，可选值包括：1, 5, 15, 30, 60
            adjustflag: 复权类型，1前复权，2后复权，3不复权，默认None（使用配置中的值）
            
        返回:
            DataFrame: 分钟级数据
        """
        # 转换交易所行情时间格式为Baostock API所需的YYYY-MM-DD格式
        # 提取日期部分（前8位）并转换格式
        if len(start_date) >= 8:
            api_start_date = f"{start_date[0:4]}-{start_date[4:6]}-{start_date[6:8]}"
        else:
            api_start_date = start_date
            
        if len(end_date) >= 8:
            api_end_date = f"{end_date[0:4]}-{end_date[4:6]}-{end_date[6:8]}"
        else:
            api_end_date = end_date
        
        # 参数验证 - 使用转换后的日期格式
        self.validate_params(code, api_start_date, api_end_date)
        
        # 处理频率格式：验证使用'5min'格式，但API调用需要使用数字格式
        if frequency.endswith('min'):
            # 如果传入的是'5min'格式，提取数字部分用于API调用
            api_frequency = frequency[:-3]  # 移除'min'后缀
            # 验证格式
            self.validate_frequency(frequency)
        else:
            # 如果传入的是数字格式，先转换为'5min'格式进行验证
            api_frequency = frequency
            freq_format = f"{frequency}min"
            self.validate_frequency(freq_format)
        
        if adjustflag is None:
            adjustflag = str(self.config.adjustflag)
        else:
            adjustflag = str(adjustflag)
        
        # 使用配置中的重试参数
        retry_count = 0
        retry_delay = self.config.retry_delay
        timeout = getattr(self.config, 'timeout', 30)  # 默认超时30秒
        self.logger.debug(f"使用配置参数: 重试次数={self.config.retry_count}, 重试延迟={retry_delay}, 超时={timeout}")
        
        while retry_count <= self.config.retry_count:
            try:
                self.logger.info(f"正在获取{code}的{frequency}数据，日期范围: {start_date} 至 {end_date} (API使用: {api_start_date} 至 {api_end_date})")
                
                # 确保连接已建立
                if not self.is_connected:
                    self.connect()
                
                # 调用Baostock API获取分钟数据
                rs = bs.query_history_k_data_plus(
                    code=code,
                    fields="date,time,open,high,low,close,volume,amount",
                    start_date=api_start_date,
                    end_date=api_end_date,
                    frequency=api_frequency,  # 使用适合API的频率格式
                    adjustflag=adjustflag
                )
                
                if rs.error_code != '0':
                    self.logger.error(f"Baostock API调用失败: {rs.error_msg}")
                    raise Exception(f"Baostock API调用失败: {rs.error_msg}")
                
                # 获取数据
                data_list = []
                while (rs.error_code == '0') & rs.next():
                    data_list.append(rs.get_row_data())
                
                # 转换为DataFrame
                df = pd.DataFrame(data_list, columns=rs.fields)
                
                # 添加元数据
                df['frequency'] = frequency
                df['source'] = 'baostock'
                
                # 转换数据格式
                df = convert_baostock_dataframe(df, frequency)
                
                self.logger.info(f"成功获取并转换{len(df)}条{frequency}数据")
                return df
                
            except Exception as e:
                retry_count += 1
                if retry_count > self.config.retry_count:
                    self.logger.error(f"获取数据失败，已达到最大重试次数: {e}")
                    raise
                self.logger.warning(f"获取数据失败，第{retry_count}次重试: {e}")
                # 指数退避策略
                wait_time = retry_delay * (2 ** (retry_count - 1))
                self.logger.info(f"等待{wait_time}秒后重试")
                time.sleep(wait_time)
    
    def get_daily_data(self, code, start_date, end_date, adjustflag=None):
        """
        获取日线数据
        
        参数:
            code: 股票代码
            start_date: 开始日期，格式为YYYY-MM-DD
            end_date: 结束日期，格式为YYYY-MM-DD
            adjustflag: 复权类型，1前复权，2后复权，3不复权，默认None（使用配置中的值）
            
        返回:
            DataFrame: 日线数据
        """
        # 参数验证
        self.validate_params(code, start_date, end_date)
        
        if adjustflag is None:
            adjustflag = str(self.config.adjustflag)
        else:
            adjustflag = str(adjustflag)
        
        # 使用配置中的重试参数
        retry_count = 0
        retry_delay = self.config.retry_delay
        timeout = getattr(self.config, 'timeout', 30)
        self.logger.debug(f"使用配置参数: 重试次数={self.config.retry_count}, 重试延迟={retry_delay}, 超时={timeout}")
        
        while retry_count <= self.config.retry_count:
            try:
                self.logger.info(f"正在获取{code}的日线数据，日期范围: {start_date} 至 {end_date}")
                
                # 确保连接已建立
                if not self.is_connected:
                    self.connect()
                
                # 调用Baostock API获取日线数据
                rs = bs.query_history_k_data_plus(
                    code=code,
                    fields="date,open,high,low,close,preclose,volume,amount,adjustflag,turn,tradestatus,pctChg,peTTM,pbMRQ,psTTM,pcfNcfTTM,isST",
                    start_date=start_date,
                    end_date=end_date,
                    frequency="d",
                    adjustflag=adjustflag
                )
                
                if rs.error_code != '0':
                    self.logger.error(f"Baostock API调用失败: {rs.error_msg}")
                    raise Exception(f"Baostock API调用失败: {rs.error_msg}")
                
                # 获取数据
                data_list = []
                while (rs.error_code == '0') & rs.next():
                    data_list.append(rs.get_row_data())
                
                # 转换为DataFrame
                df = pd.DataFrame(data_list, columns=rs.fields)
                
                # 添加元数据
                df['frequency'] = 'd'
                df['source'] = 'baostock'
                
                # 转换数据格式
                df = convert_baostock_dataframe(df, 'd')
                
                self.logger.info(f"成功获取并转换{len(df)}条日线数据")
                return df
                
            except Exception as e:
                retry_count += 1
                if retry_count > self.config.retry_count:
                    self.logger.error(f"获取日线数据失败，已达到最大重试次数: {e}")
                    raise
                self.logger.warning(f"获取日线数据失败，第{retry_count}次重试: {e}")
                # 指数退避策略
                wait_time = retry_delay * (2 ** (retry_count - 1))
                self.logger.info(f"等待{wait_time}秒后重试")
                time.sleep(wait_time)
    
    def __enter__(self):
        """
        上下文管理器入口
        """
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        上下文管理器退出
        """
        self.disconnect()
        return False  # 不抑制异常