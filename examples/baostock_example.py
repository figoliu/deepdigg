#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Baostock数据源分钟级数据测试示例

本示例专门测试使用baostock数据源获取不同频率的股票分钟数据，包括：
1. 获取5分钟数据
2. 获取15分钟数据
3. 获取30分钟数据
4. 获取60分钟数据
"""

import logging
import pandas as pd
from datetime import datetime, timedelta
from astock_data_mining.data_source.baostock_source import BaostockSource

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)


def test_minute_data_frequencies():
    """
    测试不同频率的分钟级数据获取
    """
    logger.info("开始测试不同频率的分钟级数据获取")
    
    # 测试的股票代码和时间范围
    stock_code = 'sh.000002'  # 上证指数
    # 获取昨天的日期
    yesterday = (datetime.now() - timedelta(days=1))
    # 设置交易所行情时间格式：YYYYMMDDHHMMSSsss
    # 开始时间：昨天 09:30:00.000
    start_date = yesterday.strftime('%Y%m%d') + '093000000'
    # 结束时间：昨天 15:00:00.000
    end_date = yesterday.strftime('%Y%m%d') + '150000000'
    
    # 测试的频率列表（格式必须为'5min', '15min'等，符合基类要求）
    frequencies = ['5min', '15min', '30min', '60min']
    frequency_names = {
        '5min': '5分钟',
        '15min': '15分钟', 
        '30min': '30分钟',
        '60min': '60分钟'
    }
    
    try:
        # 创建一个数据源实例，用于所有测试
        with BaostockSource() as source:
            logger.info(f"已连接到Baostock数据源")
            
            for freq in frequencies:
                try:
                    logger.info(f"\n===== 测试获取{frequency_names[freq]}数据 =====")
                    logger.info(f"获取{stock_code}的{frequency_names[freq]}数据 (开始时间: {start_date}, 结束时间: {end_date})")
                    
                    # 获取分钟数据
                    minute_df = source.get_minute_data(
                        code=stock_code,
                        start_date=start_date,
                        end_date=end_date,
                        frequency=freq
                    )
                    
                    if not minute_df.empty:
                        logger.info(f"✓ 成功获取{frequency_names[freq]}数据，共{len(minute_df)}条记录")
                        logger.info(f"数据列: {list(minute_df.columns)}")
                        
                        # 显示前3条数据
                        logger.info(f"前3条{frequency_names[freq]}数据:")
                        logger.info(minute_df.head(3).to_string())
                        
                        # 简单统计
                        logger.info(f"{frequency_names[freq]}数据统计:")
                        logger.info(f"  平均收盘价: {minute_df['close'].mean():.2f}")
                        logger.info(f"  最高价: {minute_df['high'].max():.2f}")
                        logger.info(f"  最低价: {minute_df['low'].min():.2f}")
                        logger.info(f"  最大成交量: {minute_df['volume'].max()}")
                    else:
                        logger.warning(f"⚠ 未获取到{frequency_names[freq]}数据，可能是非交易日或数据尚未更新")
                        
                except Exception as e:
                    logger.error(f"✗ 获取{frequency_names[freq]}数据失败: {e}")
                    
        logger.info("\n所有分钟级数据频率测试完成")
        
    except Exception as e:
        logger.error(f"数据源连接失败: {e}")


def main():
    """
    主函数，执行分钟级数据频率测试
    """
    logger.info("开始运行Baostock分钟级数据测试")
    
    # 执行分钟数据频率测试
    test_minute_data_frequencies()
    
    logger.info("\n测试完成")


if __name__ == "__main__":
    main()