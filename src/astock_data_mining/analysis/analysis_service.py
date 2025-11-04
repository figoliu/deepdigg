"""分析服务模块，协调AI分析和数据处理流程"""

import asyncio
from typing import Dict, Any, List, Optional
import time

from astock_data_mining.utils.logger import setup_logger
from astock_data_mining.analysis.ai_analyzer import AIAnalyzer

logger = setup_logger()

class AnalysisService:
    """分析服务类，负责协调股票数据的获取、处理和分析"""
    
    def __init__(self, config_manager, stock_service):
        """初始化分析服务
        
        Args:
            config_manager: 配置管理器实例
            stock_service: 股票数据服务实例
        """
        self.config_manager = config_manager
        self.stock_service = stock_service
        self.ai_analyzer = AIAnalyzer(config_manager)
        self.current_analysis_task = None
    
    def analyze_stock(self, stock_code: str, period: str = '1') -> Dict[str, Any]:
        """分析股票数据（同步方式）
        
        Args:
            stock_code: 股票代码
            period: 时间周期（分钟），默认1分钟
            
        Returns:
            包含分析结果的字典
        """
        try:
            # 开始计时
            start_time = time.time()
            
            # 获取股票基本信息
            logger.info(f"获取股票基本信息: {stock_code}")
            basic_info = self.stock_service.get_stock_info(stock_code)
            if not basic_info:
                return {
                    'status': 'error',
                    'message': f'无法获取股票 {stock_code} 的基本信息'
                }
            
            # 获取股票分时数据
            logger.info(f"获取股票分时数据: {stock_code}, 周期: {period}分钟")
            # 准备日期参数（最近1天的数据）
            from datetime import datetime, timedelta
            end_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            start_date = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d %H:%M:%S')
            
            stock_data = self.stock_service.get_minute_data(
                code=stock_code,
                start_date=start_date,
                end_date=end_date,
                frequency=period
            )
            
            if stock_data is None or stock_data.empty:
                return {
                    'status': 'error',
                    'message': f'无法获取股票 {stock_code} 的分时数据或数据为空'
                }
            
            # 整合数据用于分析
            analysis_data = {
                'basic_info': basic_info,
                'stock_data': stock_data
            }
            
            # 计算分析时间
            elapsed_time = time.time() - start_time
            logger.info(f"股票数据准备完成，耗时: {elapsed_time:.2f}秒")
            
            return {
                'status': 'success',
                'data': analysis_data
            }
            
        except Exception as e:
            error_msg = f"分析股票数据时出错: {str(e)}"
            logger.error(error_msg)
            return {
                'status': 'error',
                'message': error_msg
            }
    
    def analyze_stock_stream(self, stock_code: str, period: str = '1') -> Dict[str, Any]:
        """流式分析股票数据
        
        Args:
            stock_code: 股票代码
            period: 时间周期（分钟），默认1分钟
            
        Returns:
            包含生成器的字典
        """
        try:
            # 获取股票基本信息
            basic_info = self.stock_service.get_stock_info(stock_code)
            if not basic_info:
                return {
                    'status': 'error',
                    'message': f'无法获取股票 {stock_code} 的基本信息',
                    'generator': None
                }
            
            # 获取股票分时数据
            from datetime import datetime, timedelta
            end_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            start_date = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d %H:%M:%S')
            
            stock_data = self.stock_service.get_minute_data(
                code=stock_code,
                start_date=start_date,
                end_date=end_date,
                frequency=period
            )
            
            if stock_data is None or stock_data.empty:
                return {
                    'status': 'error',
                    'message': f'无法获取股票 {stock_code} 的分时数据或数据为空',
                    'generator': None
                }
            
            # 创建分析生成器
            generator = self.ai_analyzer.analyze_stock_stream(
                stock_data=stock_data,
                basic_info=basic_info
            )
            
            return {
                'status': 'success',
                'basic_info': basic_info,
                'stock_data': stock_data,
                'generator': generator
            }
            
        except Exception as e:
            error_msg = f"准备流式分析时出错: {str(e)}"
            logger.error(error_msg)
            return {
                'status': 'error',
                'message': error_msg,
                'generator': None
            }
    
    async def analyze_stock_async(self, stock_code: str, period: str = '1') -> Dict[str, Any]:
        """异步分析股票数据
        
        Args:
            stock_code: 股票代码
            period: 时间周期（分钟），默认1分钟
            
        Returns:
            包含分析结果的字典
        """
        try:
            # 开始计时
            start_time = time.time()
            
            # 创建任务并等待完成
            tasks = [
                asyncio.to_thread(self.stock_service.get_stock_basic_info, stock_code),
                asyncio.to_thread(self.stock_service.get_stock_minute_data, stock_code, period)
            ]
            
            basic_info, stock_data = await asyncio.gather(*tasks)
            
            # 检查结果
            if not basic_info:
                return {
                    'status': 'error',
                    'message': f'无法获取股票 {stock_code} 的基本信息'
                }
            
            if not stock_data or 'data_points' not in stock_data:
                return {
                    'status': 'error',
                    'message': f'无法获取股票 {stock_code} 的分时数据'
                }
            
            # 整合数据
            analysis_data = {
                'basic_info': basic_info,
                'stock_data': stock_data
            }
            
            # 计算分析时间
            elapsed_time = time.time() - start_time
            logger.info(f"异步股票数据准备完成，耗时: {elapsed_time:.2f}秒")
            
            return {
                'status': 'success',
                'data': analysis_data
            }
            
        except Exception as e:
            error_msg = f"异步分析股票数据时出错: {str(e)}"
            logger.error(error_msg)
            return {
                'status': 'error',
                'message': error_msg
            }
    
    def get_technical_indicators(self, stock_data: Dict[str, Any]) -> Dict[str, List[float]]:
        """计算技术指标
        
        Args:
            stock_data: 股票数据
            
        Returns:
            包含技术指标的字典
        """
        try:
            data_points = stock_data.get('data_points', [])
            if not data_points:
                return {}
            
            # 提取收盘价
            closes = [p['close'] for p in data_points]
            volumes = [p['volume'] for p in data_points]
            
            # 计算简单移动平均线
            sma_5 = self._calculate_sma(closes, 5)
            sma_10 = self._calculate_sma(closes, 10)
            sma_20 = self._calculate_sma(closes, 20)
            
            # 计算相对强弱指标 (RSI)
            rsi_14 = self._calculate_rsi(closes, 14)
            
            # 计算MACD
            macd, signal, histogram = self._calculate_macd(closes)
            
            # 计算成交量加权平均价
            vwap = self._calculate_vwap(closes, volumes)
            
            # 计算布林带
            upper_band, middle_band, lower_band = self._calculate_bollinger_bands(closes)
            
            return {
                'sma_5': sma_5,
                'sma_10': sma_10,
                'sma_20': sma_20,
                'rsi_14': rsi_14,
                'macd': macd,
                'macd_signal': signal,
                'macd_histogram': histogram,
                'vwap': vwap,
                'upper_band': upper_band,
                'middle_band': middle_band,
                'lower_band': lower_band
            }
            
        except Exception as e:
            logger.error(f"计算技术指标时出错: {str(e)}")
            return {}
    
    def _calculate_sma(self, prices: List[float], window: int) -> List[float]:
        """计算简单移动平均线
        
        Args:
            prices: 价格列表
            window: 窗口大小
            
        Returns:
            移动平均线列表
        """
        sma = []
        for i in range(len(prices)):
            if i < window - 1:
                sma.append(None)
            else:
                sma.append(sum(prices[i-window+1:i+1]) / window)
        return sma
    
    def _calculate_rsi(self, prices: List[float], window: int) -> List[float]:
        """计算相对强弱指标
        
        Args:
            prices: 价格列表
            window: 窗口大小
            
        Returns:
            RSI列表
        """
        rsi = []
        
        # 计算价格变化
        deltas = []
        for i in range(1, len(prices)):
            deltas.append(prices[i] - prices[i-1])
        
        # 初始化
        for i in range(window):
            rsi.append(None)
        
        # 计算第一个RSI值
        gains = [d for d in deltas[:window] if d > 0]
        losses = [-d for d in deltas[:window] if d < 0]
        
        avg_gain = sum(gains) / window if gains else 0
        avg_loss = sum(losses) / window if losses else 0
        
        if avg_loss == 0:
            rsi.append(100)
        else:
            rs = avg_gain / avg_loss
            rsi.append(100 - (100 / (1 + rs)))
        
        # 计算剩余RSI值
        for i in range(window, len(deltas)):
            delta = deltas[i]
            gain = delta if delta > 0 else 0
            loss = -delta if delta < 0 else 0
            
            avg_gain = (avg_gain * (window - 1) + gain) / window
            avg_loss = (avg_loss * (window - 1) + loss) / window
            
            if avg_loss == 0:
                rsi.append(100)
            else:
                rs = avg_gain / avg_loss
                rsi.append(100 - (100 / (1 + rs)))
        
        return rsi
    
    def _calculate_macd(self, prices: List[float], fast_period: int = 12, slow_period: int = 26, signal_period: int = 9) -> tuple:
        """计算MACD指标
        
        Args:
            prices: 价格列表
            fast_period: 快线周期
            slow_period: 慢线周期
            signal_period: 信号线周期
            
        Returns:
            (MACD线, 信号线, 柱状图) 元组
        """
        # 计算指数移动平均线
        ema_fast = self._calculate_ema(prices, fast_period)
        ema_slow = self._calculate_ema(prices, slow_period)
        
        # 计算MACD线
        macd_line = []
        for i in range(len(prices)):
            if ema_fast[i] is None or ema_slow[i] is None:
                macd_line.append(None)
            else:
                macd_line.append(ema_fast[i] - ema_slow[i])
        
        # 计算信号线
        signal_line = self._calculate_ema([v for v in macd_line if v is not None], signal_period)
        
        # 填充None值
        none_count = macd_line.count(None)
        signal_line = [None] * none_count + signal_line
        
        # 计算柱状图
        histogram = []
        for i in range(len(macd_line)):
            if macd_line[i] is None or signal_line[i] is None:
                histogram.append(None)
            else:
                histogram.append(macd_line[i] - signal_line[i])
        
        return macd_line, signal_line, histogram
    
    def _calculate_ema(self, prices: List[float], window: int) -> List[float]:
        """计算指数移动平均线
        
        Args:
            prices: 价格列表
            window: 窗口大小
            
        Returns:
            EMA列表
        """
        ema = []
        multiplier = 2 / (window + 1)
        
        # 初始化
        for i in range(window - 1):
            ema.append(None)
        
        # 第一个EMA值为简单移动平均
        if len(prices) >= window:
            sma = sum(prices[:window]) / window
            ema.append(sma)
            
            # 计算剩余EMA值
            for i in range(window, len(prices)):
                new_ema = (prices[i] - ema[-1]) * multiplier + ema[-1]
                ema.append(new_ema)
        
        return ema
    
    def _calculate_vwap(self, prices: List[float], volumes: List[float]) -> List[float]:
        """计算成交量加权平均价
        
        Args:
            prices: 价格列表
            volumes: 成交量列表
            
        Returns:
            VWAP列表
        """
        vwap = []
        cumulative_price_volume = 0
        cumulative_volume = 0
        
        for price, volume in zip(prices, volumes):
            cumulative_price_volume += price * volume
            cumulative_volume += volume
            
            if cumulative_volume > 0:
                vwap.append(cumulative_price_volume / cumulative_volume)
            else:
                vwap.append(price)  # 避免除以零
        
        return vwap
    
    def _calculate_bollinger_bands(self, prices: List[float], window: int = 20, std_dev: float = 2) -> tuple:
        """计算布林带
        
        Args:
            prices: 价格列表
            window: 窗口大小
            std_dev: 标准差倍数
            
        Returns:
            (上轨, 中轨, 下轨) 元组
        """
        # 计算中轨 (SMA)
        middle_band = self._calculate_sma(prices, window)
        
        # 计算标准差
        std = []
        for i in range(len(prices)):
            if i < window - 1:
                std.append(0)
            else:
                window_prices = prices[i-window+1:i+1]
                mean = sum(window_prices) / window
                variance = sum((p - mean) ** 2 for p in window_prices) / window
                std.append((variance ** 0.5) * std_dev)
        
        # 计算上轨和下轨
        upper_band = []
        lower_band = []
        
        for m, s in zip(middle_band, std):
            if m is None:
                upper_band.append(None)
                lower_band.append(None)
            else:
                upper_band.append(m + s)
                lower_band.append(m - s)
        
        return upper_band, middle_band, lower_band
    
    def validate_analysis_parameters(self, stock_code: str, period: str) -> Dict[str, Any]:
        """验证分析参数
        
        Args:
            stock_code: 股票代码
            period: 时间周期
            
        Returns:
            验证结果
        """
        # 验证股票代码格式
        if not stock_code or not isinstance(stock_code, str):
            return {
                'valid': False,
                'message': '股票代码必须是非空字符串'
            }
        
        # 验证周期
        valid_periods = ['1', '5', '15', '30', '60']
        if period not in valid_periods:
            return {
                'valid': False,
                'message': f'无效的时间周期。支持的周期：{', '.join(valid_periods)}'
            }
        
        # 验证API密钥
        if not self.config_manager.get_deepseek_api_key():
            return {
                'valid': True,
                'warning': '未配置DeepSeek API密钥，将无法进行AI分析',
                'api_key_missing': True
            }
        
        return {
            'valid': True
        }