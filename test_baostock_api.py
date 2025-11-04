#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""测试baostock分钟数据API可用性脚本"""

import baostock as bs
import pandas as pd
import logging
import time
from datetime import datetime, timedelta

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("baostock_api_test")

def test_baostock_minute_api():
    """测试baostock分钟数据获取接口"""
    logger.info("开始测试baostock分钟数据获取接口")
    
    # 初始化结果列表
    results = []
    
    # 登录系统
    try:
        lg = bs.login()
        if lg.error_code != '0':
            logger.error(f"登录失败: {lg.error_msg}")
            return {
                "api_name": "baostock_query_history_k_data_plus",
                "status": "登录失败",
                "error_msg": lg.error_msg,
                "results": []
            }
        logger.info("登录成功")
        
        # 设置测试日期范围（最近3个交易日）
        end_date = datetime.now().strftime('%Y-%m-%d')
        start_date = (datetime.now() - timedelta(days=10)).strftime('%Y-%m-%d')
        
        # 测试几个不同的股票代码和周期
        test_cases = [
            {"stock_code": "sh.600000", "frequency": "5"},  # 5分钟K线
            {"stock_code": "sz.000001", "frequency": "15"}, # 15分钟K线
            {"stock_code": "sh.600000", "frequency": "30"}, # 30分钟K线
            {"stock_code": "sz.000001", "frequency": "60"}  # 60分钟K线
        ]
        
        # 分钟线字段：date,time,code,open,high,low,close,volume,amount,adjustflag
        minute_fields = "date,time,code,open,high,low,close,volume,amount,adjustflag"
        
        for case in test_cases:
            stock_code = case["stock_code"]
            frequency = case["frequency"]
            
            logger.info(f"测试股票: {stock_code}, 周期: {frequency}分钟")
            start_time = time.time()
            
            try:
                # 查询分钟线数据
                rs = bs.query_history_k_data_plus(
                    code=stock_code,
                    fields=minute_fields,
                    start_date=start_date,
                    end_date=end_date,
                    frequency=frequency,
                    adjustflag="3"  # 3: 不复权, 1: 后复权, 2: 前复权
                )
                
                if rs.error_code != '0':
                    end_time = time.time()
                    duration = round(end_time - start_time, 2)
                    result = {
                        "stock_code": stock_code,
                        "frequency": frequency,
                        "status": "失败",
                        "reason": rs.error_msg,
                        "duration": duration,
                        "data_count": 0
                    }
                    logger.error(f"API调用失败: {stock_code}, 错误: {rs.error_msg}")
                else:
                    # 解析结果集
                    data_list = []
                    while (rs.error_code == '0') & rs.next():
                        data_list.append(rs.get_row_data())
                    
                    if len(data_list) == 0:
                        end_time = time.time()
                        duration = round(end_time - start_time, 2)
                        result = {
                            "stock_code": stock_code,
                            "frequency": frequency,
                            "status": "空数据",
                            "reason": "未返回任何数据记录",
                            "duration": duration,
                            "data_count": 0
                        }
                        logger.warning(f"未获取到数据: {stock_code}")
                    else:
                        # 转换为DataFrame
                        df = pd.DataFrame(data_list, columns=rs.fields)
                        end_time = time.time()
                        duration = round(end_time - start_time, 2)
                        
                        result = {
                            "stock_code": stock_code,
                            "frequency": frequency,
                            "status": "成功",
                            "reason": "",
                            "duration": duration,
                            "data_count": len(df),
                            "columns": list(df.columns)
                        }
                        logger.info(f"成功获取数据: {stock_code}, 共{len(df)}条记录, 耗时{duration}秒")
                        
                        # 打印前几行数据用于验证
                        logger.info(f"数据预览:\n{df.head()}")
                        
                        # 验证数据质量
                        if not df.empty:
                            # 检查关键字段是否有数据
                            if 'close' in df.columns and not df['close'].empty:
                                logger.info(f"收盘价字段检查: 最大值={df['close'].max()}, 最小值={df['close'].min()}")
                            if 'volume' in df.columns and not df['volume'].empty:
                                logger.info(f"成交量字段检查: 最大值={df['volume'].max()}, 最小值={df['volume'].min()}")
            
            except Exception as e:
                end_time = time.time()
                duration = round(end_time - start_time, 2)
                result = {
                    "stock_code": stock_code,
                    "frequency": frequency,
                    "status": "异常",
                    "reason": str(e),
                    "duration": duration,
                    "data_count": 0
                }
                logger.error(f"接口调用异常: {stock_code}, 错误: {str(e)}")
            
            results.append(result)
            # 避免频繁请求
            time.sleep(1)
        
    except Exception as e:
        logger.error(f"测试过程中发生异常: {str(e)}")
        return {
            "api_name": "baostock_query_history_k_data_plus",
            "status": "测试异常",
            "error_msg": str(e),
            "results": results
        }
    finally:
        # 登出系统
        bs.logout()
        logger.info("已登出系统")
    
    # 汇总测试结果
    success_count = sum(1 for r in results if r["status"] == "成功")
    total_count = len(results)
    
    return {
        "api_name": "baostock_query_history_k_data_plus",
        "status": "测试完成",
        "success_rate": f"{success_count}/{total_count}",
        "results": results
    }

def test_baostock_daily_api():
    """测试baostock日线数据获取接口（作为对比参考）"""
    logger.info("开始测试baostock日线数据获取接口")
    
    # 初始化结果列表
    results = []
    
    # 登录系统
    try:
        lg = bs.login()
        if lg.error_code != '0':
            logger.error(f"登录失败: {lg.error_msg}")
            return {
                "api_name": "baostock_query_history_k_data_plus_daily",
                "status": "登录失败",
                "error_msg": lg.error_msg,
                "results": []
            }
        logger.info("登录成功")
        
        # 设置测试日期范围
        end_date = datetime.now().strftime('%Y-%m-%d')
        start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        
        # 测试日线数据
        test_cases = [
            {"stock_code": "sh.600000", "frequency": "d"},  # 日线
        ]
        
        # 日线字段
        daily_fields = "date,code,open,high,low,close,preclose,volume,amount,adjustflag"
        
        for case in test_cases:
            stock_code = case["stock_code"]
            frequency = case["frequency"]
            
            logger.info(f"测试股票: {stock_code}, 周期: 日线")
            start_time = time.time()
            
            try:
                # 查询日线数据
                rs = bs.query_history_k_data_plus(
                    code=stock_code,
                    fields=daily_fields,
                    start_date=start_date,
                    end_date=end_date,
                    frequency=frequency,
                    adjustflag="3"
                )
                
                if rs.error_code != '0':
                    end_time = time.time()
                    duration = round(end_time - start_time, 2)
                    result = {
                        "stock_code": stock_code,
                        "frequency": frequency,
                        "status": "失败",
                        "reason": rs.error_msg,
                        "duration": duration,
                        "data_count": 0
                    }
                    logger.error(f"API调用失败: {stock_code}, 错误: {rs.error_msg}")
                else:
                    # 解析结果集
                    data_list = []
                    while (rs.error_code == '0') & rs.next():
                        data_list.append(rs.get_row_data())
                    
                    # 转换为DataFrame
                    df = pd.DataFrame(data_list, columns=rs.fields)
                    end_time = time.time()
                    duration = round(end_time - start_time, 2)
                    
                    result = {
                        "stock_code": stock_code,
                        "frequency": frequency,
                        "status": "成功",
                        "reason": "",
                        "duration": duration,
                        "data_count": len(df),
                        "columns": list(df.columns)
                    }
                    logger.info(f"成功获取日线数据: {stock_code}, 共{len(df)}条记录, 耗时{duration}秒")
                    logger.info(f"数据预览:\n{df.head()}")
                    
            except Exception as e:
                end_time = time.time()
                duration = round(end_time - start_time, 2)
                result = {
                    "stock_code": stock_code,
                    "frequency": frequency,
                    "status": "异常",
                    "reason": str(e),
                    "duration": duration,
                    "data_count": 0
                }
                logger.error(f"接口调用异常: {stock_code}, 错误: {str(e)}")
            
            results.append(result)
            time.sleep(1)
        
    except Exception as e:
        logger.error(f"测试过程中发生异常: {str(e)}")
    finally:
        # 登出系统
        bs.logout()
        logger.info("已登出系统")
    
    return {
        "api_name": "baostock_query_history_k_data_plus_daily",
        "status": "测试完成",
        "results": results
    }


def main():
    """主函数"""
    logger.info("===== 开始测试baostock API =====")
    
    # 先测试日线数据（作为基础验证）
    daily_result = test_baostock_daily_api()
    logger.info(f"日线测试结果: {daily_result['status']}")
    
    # 再测试分钟线数据
    minute_result = test_baostock_minute_api()
    logger.info(f"分钟线测试结果: {minute_result['status']}")
    logger.info(f"分钟线成功率: {minute_result.get('success_rate', 'N/A')}")
    
    # 输出详细结果
    logger.info("\n===== 测试详细结果 =====")
    for result in minute_result['results']:
        logger.info(f"股票: {result['stock_code']}, 周期: {result['frequency']}分钟, 状态: {result['status']}")
        if result['reason']:
            logger.info(f"  原因: {result['reason']}")
        logger.info(f"  耗时: {result['duration']}秒, 数据量: {result['data_count']}")
    
    logger.info("===== 测试完成 =====")


if __name__ == "__main__":
    main()