"""AI分析器模块，负责调用DeepSeek API进行股票数据分析"""

import json
import requests
import time
from typing import Dict, List, Any, Generator
import asyncio
import aiohttp

from astock_data_mining.utils.logger import setup_logger

logger = setup_logger()

class AIAnalyzer:
    """AI分析器类"""
    
    def __init__(self, config_manager):
        """初始化AI分析器
        
        Args:
            config_manager: 配置管理器实例
        """
        self.config_manager = config_manager
        self.api_url = "https://api.deepseek.com/v1/chat/completions"
    
    def analyze_stock_stream(self, stock_data: Dict[str, Any], basic_info: Dict[str, Any]) -> Generator[str, None, None]:
        """流式分析股票数据
        
        Args:
            stock_data: 股票分时数据
            basic_info: 股票基本信息
            
        Yields:
            分析结果文本片段
        """
        try:
            # 检查API密钥
            api_key = self.config_manager.get_deepseek_api_key()
            if not api_key:
                yield "错误：未配置DeepSeek API密钥。请在设置中配置API密钥以使用深度分析功能。"
                return
            
            # 准备分析提示
            prompt = self._prepare_analysis_prompt(stock_data, basic_info)
            
            # 调用API进行流式分析
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}"
            }
            
            # API请求体
            payload = {
                "model": "deepseek-chat",
                "messages": [
                    {
                        "role": "system",
                        "content": "你是一位专业的股票分析师，擅长分析股票分时数据、识别市场模式和趋势。请提供深入、专业且有价值的分析。使用中文回答。"
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "stream": True,
                "max_tokens": 2000,
                "temperature": 0.7
            }
            
            logger.info(f"调用DeepSeek API进行股票分析: {basic_info.get('code', '')}")
            
            # 发送请求并处理流式响应
            response = requests.post(
                self.api_url,
                headers=headers,
                json=payload,
                stream=True
            )
            
            # 检查响应状态
            if response.status_code != 200:
                error_msg = f"API调用失败: {response.status_code} - {response.text}"
                logger.error(error_msg)
                yield f"错误：{error_msg}"
                return
            
            # 处理流式响应
            full_response = ""
            for chunk in response.iter_lines():
                if chunk:
                    # 处理SSE格式
                    chunk_str = chunk.decode('utf-8')
                    if chunk_str.startswith('data: '):
                        data = chunk_str[6:]
                        
                        # 检查是否是完成消息
                        if data == '[DONE]':
                            break
                        
                        try:
                            # 解析JSON
                            chunk_data = json.loads(data)
                            
                            # 获取文本内容
                            if ('choices' in chunk_data and 
                                chunk_data['choices'] and 
                                'delta' in chunk_data['choices'][0] and 
                                'content' in chunk_data['choices'][0]['delta']):
                                content = chunk_data['choices'][0]['delta']['content']
                                full_response += content
                                
                                # 分段返回，避免每次只返回一个字符
                                if len(full_response) >= 50 or (content and any(p in content for p in ['.', '!', '?', '。', '！', '？', '\n'])):
                                    yield full_response
                                    full_response = ""
                                    
                                # 添加小延迟，模拟思考过程
                                time.sleep(0.05)
                        except json.JSONDecodeError:
                            logger.error(f"解析响应块失败: {data}")
            
            # 返回剩余内容
            if full_response:
                yield full_response
            
            logger.info(f"股票分析完成: {basic_info.get('code', '')}")
            
        except Exception as e:
            error_msg = f"分析过程出错: {str(e)}"
            logger.error(error_msg)
            yield f"错误：{error_msg}"
    
    async def analyze_stock_stream_async(self, stock_data: Dict[str, Any], basic_info: Dict[str, Any]) -> Generator[str, None, None]:
        """异步流式分析股票数据
        
        Args:
            stock_data: 股票分时数据
            basic_info: 股票基本信息
            
        Yields:
            分析结果文本片段
        """
        try:
            # 检查API密钥
            api_key = self.config_manager.get_deepseek_api_key()
            if not api_key:
                yield "错误：未配置DeepSeek API密钥。请在设置中配置API密钥以使用深度分析功能。"
                return
            
            # 准备分析提示
            prompt = self._prepare_analysis_prompt(stock_data, basic_info)
            
            # 调用API进行流式分析
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}"
            }
            
            # API请求体
            payload = {
                "model": "deepseek-chat",
                "messages": [
                    {
                        "role": "system",
                        "content": "你是一位专业的股票分析师，擅长分析股票分时数据、识别市场模式和趋势。请提供深入、专业且有价值的分析。使用中文回答。"
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "stream": True,
                "max_tokens": 2000,
                "temperature": 0.7
            }
            
            logger.info(f"异步调用DeepSeek API进行股票分析: {basic_info.get('code', '')}")
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    self.api_url,
                    headers=headers,
                    json=payload
                ) as response:
                    # 检查响应状态
                    if response.status != 200:
                        error_msg = f"API调用失败: {response.status} - {await response.text()}"
                        logger.error(error_msg)
                        yield f"错误：{error_msg}"
                        return
                    
                    # 处理流式响应
                    full_response = ""
                    async for chunk in response.content:
                        if chunk:
                            # 处理SSE格式
                            chunk_str = chunk.decode('utf-8')
                            if chunk_str.startswith('data: '):
                                data = chunk_str[6:]
                                
                                # 检查是否是完成消息
                                if data == '[DONE]':
                                    break
                                
                                try:
                                    # 解析JSON
                                    chunk_data = json.loads(data)
                                    
                                    # 获取文本内容
                                    if ('choices' in chunk_data and 
                                        chunk_data['choices'] and 
                                        'delta' in chunk_data['choices'][0] and 
                                        'content' in chunk_data['choices'][0]['delta']):
                                        content = chunk_data['choices'][0]['delta']['content']
                                        full_response += content
                                        
                                        # 分段返回
                                        if len(full_response) >= 50 or (content and any(p in content for p in ['.', '!', '?', '。', '！', '？', '\n'])):
                                            yield full_response
                                            full_response = ""
                                            
                                            # 添加小延迟
                                            await asyncio.sleep(0.05)
                                except json.JSONDecodeError:
                                    logger.error(f"解析响应块失败: {data}")
                    
                    # 返回剩余内容
                    if full_response:
                        yield full_response
            
            logger.info(f"异步股票分析完成: {basic_info.get('code', '')}")
            
        except Exception as e:
            error_msg = f"异步分析过程出错: {str(e)}"
            logger.error(error_msg)
            yield f"错误：{error_msg}"
    
    def _prepare_analysis_prompt(self, stock_data: Dict[str, Any], basic_info: Dict[str, Any]) -> str:
        """准备分析提示
        
        Args:
            stock_data: 股票分时数据
            basic_info: 股票基本信息
            
        Returns:
            分析提示文本
        """
        # 提取关键数据
        stock_code = basic_info.get('code', '')
        stock_name = basic_info.get('name', '')
        industry = basic_info.get('industry', '')
        period = stock_data.get('period', '')
        data_points = stock_data.get('data_points', [])
        
        # 计算统计数据
        if data_points:
            # 价格数据
            prices = [p['close'] for p in data_points]
            volumes = [p['volume'] for p in data_points]
            
            # 计算价格变化
            price_changes = [(prices[i] - prices[i-1]) / prices[i-1] * 100 
                           for i in range(1, len(prices))]
            price_changes.insert(0, 0)  # 第一个数据点涨跌幅为0
            
            # 计算统计信息
            start_price = prices[0]
            end_price = prices[-1]
            max_price = max(prices)
            min_price = min(prices)
            avg_volume = sum(volumes) / len(volumes)
            total_change = (end_price - start_price) / start_price * 100
            
            # 获取最近几个数据点进行详细分析
            recent_points = data_points[-20:]  # 最近20个数据点
            recent_data_str = "\n最近数据点:\n"
            for point in recent_points:
                recent_data_str += f"时间: {point['time']}, 价格: {point['close']:.2f}, 成交量: {point['volume']}\n"
        else:
            start_price = end_price = max_price = min_price = avg_volume = total_change = 0
            recent_data_str = "\n无数据点可用"
        
        # 构建分析提示
        prompt = f"""
请分析以下股票的分时数据，并提供专业、深入的分析报告：

股票基本信息：
- 股票代码：{stock_code}
- 股票名称：{stock_name}
- 所属行业：{industry}
- 时间周期：{period}

统计概览：
- 起始价格：{start_price:.2f}
- 结束价格：{end_price:.2f}
- 最大价格：{max_price:.2f}
- 最小价格：{min_price:.2f}
- 总涨跌幅：{total_change:.2f}%
- 平均成交量：{avg_volume:.0f}

{recent_data_str}

请提供以下内容的分析：
1. 价格走势分析：描述股票价格的整体走势，包括主要波动、支撑位和阻力位
2. 成交量分析：分析成交量变化与价格变动的关系
3. 技术指标解读：基于分时数据解读可能的技术指标信号
4. 市场情绪分析：基于价格和成交量判断市场情绪
5. 短期预测：基于当前走势提供短期价格走势预测
6. 风险提示：指出可能影响股价的风险因素

请使用专业但易懂的语言，分析要深入且有见解。
"""
        
        return prompt
    
    def validate_api_key(self, api_key: str) -> bool:
        """验证API密钥是否有效
        
        Args:
            api_key: DeepSeek API密钥
            
        Returns:
            密钥是否有效
        """
        try:
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}"
            }
            
            payload = {
                "model": "deepseek-chat",
                "messages": [
                    {
                        "role": "user",
                        "content": "测试"
                    }
                ],
                "max_tokens": 1
            }
            
            response = requests.post(
                self.api_url,
                headers=headers,
                json=payload
            )
            
            return response.status_code == 200
            
        except Exception as e:
            logger.error(f"验证API密钥失败: {str(e)}")
            return False