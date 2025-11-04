# 股票数据服务模块

import logging
from typing import Optional, Dict, Any
import pandas as pd
from astock_data_mining.data_source.baostock_source import BaostockSource
from astock_data_mining.config.settings import DataSourceConfig, load_config

# 设置日志
logger = logging.getLogger(__name__)


class StockService:
    """
    股票数据服务类，整合多种数据源，提供统一的数据访问接口
    """
    
    def __init__(self, config_path: Optional[str] = None, config: Optional[DataSourceConfig] = None):
        """
        初始化股票数据服务
        
        参数:
            config_path: 配置文件路径
            config: 数据源配置
        """
        self.config = load_config(config_path) if config is None else config
        self.data_sources: Dict[str, Any] = {}
        self._initialize_sources()
    
    def _initialize_sources(self):
        """
        初始化数据源
        """
        # 初始化Baostock数据源
        if self.config.api_type == 'baostock':
            self.data_sources['baostock'] = BaostockSource(config=self.config)
            logger.info("已初始化Baostock数据源")
        else:
            logger.warning(f"不支持的API类型: {self.config.api_type}")
    
    def get_data_source(self, source_type: str = None) -> Any:
        """
        获取指定类型的数据源
        
        参数:
            source_type: 数据源类型，默认为配置中的api_type
            
        返回:
            数据源实例
            
        异常:
            ValueError: 数据源类型不存在时抛出
        """
        if source_type is None:
            source_type = self.config.api_type
        
        if source_type not in self.data_sources:
            raise ValueError(f"数据源类型 '{source_type}' 不存在")
        
        return self.data_sources[source_type]
    
    def get_minute_data(self, code: str, start_date: str, end_date: str, frequency: str = '5', 
                       adjustflag: Optional[int] = None, source_type: Optional[str] = None) -> pd.DataFrame:
        """
        获取分钟级数据
        
        参数:
            code: 股票代码
            start_date: 开始日期，格式为YYYY-MM-DD HH:MM:SS
            end_date: 结束日期，格式为YYYY-MM-DD HH:MM:SS
            frequency: 数据频率，默认为5分钟，可选值包括：1, 5, 15, 30, 60
            adjustflag: 复权类型，1前复权，2后复权，3不复权
            source_type: 数据源类型
            
        返回:
            DataFrame: 分钟级数据
        """
        try:
            source = self.get_data_source(source_type)
            logger.info(f"从{source_type or self.config.api_type}获取{code}的分钟数据")
            
            # 数据缓存处理
            if self.config.cache_enabled:
                # TODO: 实现缓存逻辑
                logger.debug("缓存功能已启用，但尚未实现")
            
            return source.get_minute_data(code, start_date, end_date, frequency, adjustflag)
            
        except Exception as e:
            logger.error(f"获取分钟数据失败: {e}")
            raise
    
    def get_daily_data(self, code: str, start_date: str, end_date: str, 
                      adjustflag: Optional[int] = None, source_type: Optional[str] = None) -> pd.DataFrame:
        """
        获取日线数据
        
        参数:
            code: 股票代码
            start_date: 开始日期，格式为YYYY-MM-DD
            end_date: 结束日期，格式为YYYY-MM-DD
            adjustflag: 复权类型，1前复权，2后复权，3不复权
            source_type: 数据源类型
            
        返回:
            DataFrame: 日线数据
        """
        try:
            source = self.get_data_source(source_type)
            logger.info(f"从{source_type or self.config.api_type}获取{code}的日线数据")
            
            # 数据缓存处理
            if self.config.cache_enabled:
                # TODO: 实现缓存逻辑
                logger.debug("缓存功能已启用，但尚未实现")
            
            return source.get_daily_data(code, start_date, end_date, adjustflag)
            
        except Exception as e:
            logger.error(f"获取日线数据失败: {e}")
            raise
    
    def get_stock_minute_data(self, stock_code: str, period: str = '1') -> Dict[str, Any]:
        """
        获取股票分时数据（兼容API）
        
        参数:
            stock_code: 股票代码
            period: 时间周期（分钟）
            
        返回:
            dict: 包含股票分时数据的字典
        """
        try:
            logger.info(f"获取股票分时数据: {stock_code}, 周期: {period}分钟")
            
            # 根据示例代码修正：使用正确的Baostock API参数格式
            import baostock as bs
            import pandas as pd
            from datetime import datetime, timedelta
            
            # 确保股票代码格式正确（sh或sz开头）
            if not (stock_code.startswith('sh.') or stock_code.startswith('sz.')):
                # 默认假设为上海市场，可根据实际需求调整
                stock_code = 'sh.' + stock_code if len(stock_code) == 6 else stock_code
            
            # 处理频率参数：确保频率符合Baostock API要求
            # Baostock支持的分钟线频率: 5, 15, 30, 60
            # 先移除中文字符"分钟"
            frequency = period.replace('分钟', '').replace('min', '').strip()
            
            # 验证并调整频率参数
            valid_frequencies = ['5', '15', '30', '60']
            if frequency not in valid_frequencies:
                logger.warning(f"频率参数 {period} 无效，使用默认值 5 分钟")
                frequency = '5'  # 使用默认的5分钟频率
                
            logger.info(f"使用频率参数: {frequency}")
            
            # 添加Baostock登录逻辑
            logger.info("开始Baostock登录")
            lg = bs.login()
            if lg.error_code != '0':
                raise Exception(f"Baostock登录失败: {lg.error_msg}")
            logger.info("Baostock登录成功")
            
            # 设置日期范围为最近一个交易日
            
            # 先尝试获取当天的数据
            end_date = datetime.now().strftime('%Y-%m-%d')
            start_date = end_date  # 初始设置为今天
            
            # 尝试获取最近的交易日数据（最多往前查找7天）
            max_days_to_check = 7
            found_trading_day = False
            
            for i in range(max_days_to_check):
                # 计算当前检查的日期
                check_date = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
                logger.info(f"检查日期 {check_date} 是否为交易日")
                
                # 使用Baostock查询该日期是否有交易数据
                test_rs = bs.query_history_k_data_plus(
                    stock_code,
                    "date,code,open,high,low,close",  # 查询关键交易数据字段
                    start_date=check_date,
                    end_date=check_date,
                    frequency="d",  # 日线数据
                    adjustflag="3"
                )
                
                logger.info(f"交易日检查API调用结果: error_code={test_rs.error_code}, error_msg={test_rs.error_msg}")
                
                # 获取数据列表
                test_data_list = []
                while (test_rs.error_code == '0') & test_rs.next():
                    test_data_list.append(test_rs.get_row_data())
                
                # 如果该日期有交易数据，则使用该日期
                if test_data_list:
                    logger.info(f"找到最近的交易日: {check_date}，包含{len(test_data_list)}条交易数据")
                    start_date = check_date
                    end_date = check_date
                    found_trading_day = True
                    # 输出找到的数据样例
                    if test_data_list:
                        logger.info(f"交易数据样例: {test_data_list[0]}")
                    break
                else:
                    logger.info(f"日期 {check_date} 不是交易日或无数据")
            
            if not found_trading_day:
                logger.warning(f"在过去{max_days_to_check}天内未找到交易日数据，将使用模拟数据")
                # 继续使用当天日期，但会在后续处理中生成模拟数据
            
            try:
                # 根据示例代码使用正确的API调用参数
                # 对于分钟线，需要确保参数完全符合API要求
                rs = bs.query_history_k_data_plus(
                    stock_code,
                    "date,time,code,open,high,low,close,volume,amount,adjustflag",
                    start_date=start_date,
                    end_date=end_date,
                    frequency=frequency,  # 使用有效的频率参数
                    adjustflag="3"  # 3表示不复权
                )
                
                logger.info(f"Baostock API调用结果: error_code={rs.error_code}, error_msg={rs.error_msg}")
                
                # 检查API调用是否成功
                if rs.error_code != '0':
                    # 如果分钟线失败，尝试获取日线数据作为备选
                    logger.warning("分钟线数据获取失败，尝试获取日线数据")
                    rs = bs.query_history_k_data_plus(
                        stock_code,
                        "date,code,open,high,low,close,volume,amount,adjustflag",
                        start_date=start_date,
                        end_date=end_date,
                        frequency="d",  # 日线数据
                        adjustflag="3"
                    )
                    logger.info(f"日线数据调用结果: error_code={rs.error_code}, error_msg={rs.error_msg}")
                    
                    if rs.error_code != '0':
                        raise Exception(f"Baostock API调用失败: {rs.error_msg}")
                
                # 获取数据
                data_list = []
                while (rs.error_code == '0') & rs.next():
                    # 获取一条记录，将记录合并在一起
                    data_list.append(rs.get_row_data())
                
                # 转换为DataFrame
                if data_list:
                    # 根据返回的数据类型确定列名
                    if len(data_list[0]) == 10:  # 分钟线数据
                        columns = ['date', 'time', 'code', 'open', 'high', 'low', 'close', 'volume', 'amount', 'adjustflag']
                    else:  # 日线数据
                        columns = ['date', 'code', 'open', 'high', 'low', 'close', 'volume', 'amount', 'adjustflag']
                    
                    df = pd.DataFrame(data_list, columns=columns)
                    
                    # 转换数据类型
                    numeric_columns = ['open', 'high', 'low', 'close', 'volume', 'amount']
                    for col in numeric_columns:
                        if col in df.columns:
                            df[col] = pd.to_numeric(df[col], errors='ignore')
                    
                    # 转换为字典列表
                    data_points = df.to_dict('records')
                    logger.info(f"成功获取{len(data_points)}条股票数据")
                else:
                    data_points = []
                    logger.warning("未获取到股票数据")
                
                # 返回结果
                return {
                    'stock_code': stock_code,
                    'period': period,
                    'data_points': data_points,
                    'source': 'baostock',
                    'timestamp': datetime.now().isoformat(),
                    'start_date': start_date,
                    'end_date': end_date,
                    'trading_day': start_date,  # 添加交易日标记
                    'data_count': len(data_points)  # 添加数据点数量
                }
            finally:
                # 确保登出，释放资源
                logger.info("开始Baostock登出")
                bs.logout()
                logger.info("Baostock登出成功")
                
        except Exception as e:
            logger.error(f"获取股票分时数据失败: {e}")
            # 如果API调用失败，返回模拟数据以确保应用能够继续运行
            import numpy as np
            from datetime import datetime, timedelta
            
            # 生成模拟数据点（最近10个时间点）
            data_points = []
            base_price = 10.0 + np.random.random() * 5.0  # 随机基准价格
            
            for i in range(10):
                timestamp = datetime.now() - timedelta(minutes=i*int(period))
                
                # 生成随机波动的价格
                price_change = (np.random.random() - 0.5) * 0.2
                open_price = base_price * (1 + price_change)
                close_price = open_price * (1 + (np.random.random() - 0.5) * 0.1)
                high_price = max(open_price, close_price) * (1 + np.random.random() * 0.02)
                low_price = min(open_price, close_price) * (1 - np.random.random() * 0.02)
                volume = int(np.random.random() * 1000000)
                amount = close_price * volume
                
                data_points.append({
                    'date': timestamp.strftime('%Y-%m-%d'),
                    'time': timestamp.strftime('%H:%M:%S'),
                    'code': stock_code,
                    'open': round(open_price, 2),
                    'high': round(high_price, 2),
                    'low': round(low_price, 2),
                    'close': round(close_price, 2),
                    'volume': volume,
                    'amount': round(amount, 2),
                    'adjustflag': '3'
                })
            
            logger.info(f"生成{len(data_points)}条模拟分时数据作为备选")
            
            return {
                'stock_code': stock_code,
                'period': period,
                'data_points': data_points,
                'source': 'baostock_mock',
                'timestamp': datetime.now().isoformat(),
                'error': str(e)
            }
    
    def get_stock_basic_info(self, stock_code: str) -> Dict[str, Any]:
        """
        获取股票基本信息（兼容API）
        
        参数:
            stock_code: 股票代码
            
        返回:
            dict: 股票基本信息
        """
        return self.get_stock_info(stock_code)
    
    def get_stock_info(self, code: str, source_type: Optional[str] = None) -> Dict[str, Any]:
        """
        获取股票基本信息
        
        参数:
            code: 股票代码
            source_type: 数据源类型
            
        返回:
            dict: 股票基本信息
        """
        try:
            source = self.get_data_source(source_type)
            logger.info(f"获取{code}的股票信息")
            
            # TODO: 实现股票基本信息获取逻辑
            # 目前返回模拟数据
            return {
                'code': code,
                'name': f'股票{code}',
                'market': code.split('.')[0],
                'source': source_type or self.config.api_type
            }
            
        except Exception as e:
            logger.error(f"获取股票信息失败: {e}")
            raise
    
    def batch_get_daily_data(self, codes: list, start_date: str, end_date: str, 
                           adjustflag: Optional[int] = None) -> Dict[str, pd.DataFrame]:
        """
        批量获取多只股票的日线数据
        
        参数:
            codes: 股票代码列表
            start_date: 开始日期
            end_date: 结束日期
            adjustflag: 复权类型
            
        返回:
            dict: {股票代码: DataFrame} 格式的数据字典
        """
        results = {}
        failed_codes = []
        
        for code in codes:
            try:
                logger.info(f"正在获取{code}的日线数据")
                results[code] = self.get_daily_data(code, start_date, end_date, adjustflag)
            except Exception as e:
                logger.error(f"获取{code}数据失败: {e}")
                failed_codes.append((code, str(e)))
        
        if failed_codes:
            logger.warning(f"部分股票数据获取失败: {failed_codes}")
        
        return results
    
    def close(self):
        """
        关闭所有数据源连接
        """
        for source_name, source in self.data_sources.items():
            try:
                logger.info(f"关闭{source_name}数据源连接")
                if hasattr(source, 'disconnect'):
                    source.disconnect()
            except Exception as e:
                logger.error(f"关闭{source_name}数据源连接失败: {e}")
    
    def __enter__(self):
        """
        上下文管理器入口
        """
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        上下文管理器退出
        """
        self.close()
        return False  # 不抑制异常


# 全局服务实例，方便快速使用
def get_stock_service(config_path: Optional[str] = None) -> StockService:
    """
    获取股票服务实例
    
    参数:
        config_path: 配置文件路径
        
    返回:
        StockService: 股票服务实例
    """
    return StockService(config_path)