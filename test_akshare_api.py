#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""测试akshare接口可用性脚本"""

import akshare as ak
import pandas as pd
import logging
import time
from datetime import datetime

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("akshare_api_test")

def test_stock_minute_api():
    """测试分时数据获取接口"""
    logger.info("开始测试分时数据获取接口 stock_zh_a_minute")
    
    try:
        # 测试几个不同的股票代码和周期
        test_cases = [
            {"stock_code": "sh600000", "period": "1"},
            {"stock_code": "sz000001", "period": "5"}
        ]
        
        results = []
        for case in test_cases:
            stock_code = case["stock_code"]
            period = case["period"]
            
            logger.info(f"测试股票: {stock_code}, 周期: {period}分钟")
            start_time = time.time()
            
            try:
                df = ak.stock_zh_a_minute(
                    symbol=stock_code,
                    period=period,
                    adjust="None"
                )
                
                end_time = time.time()
                duration = round(end_time - start_time, 2)
                
                if df is None:
                    result = {
                        "stock_code": stock_code,
                        "period": period,
                        "status": "失败",
                        "reason": "返回None",
                        "duration": duration,
                        "data_count": 0
                    }
                    logger.error(f"接口返回None: {stock_code}")
                elif df.empty:
                    result = {
                        "stock_code": stock_code,
                        "period": period,
                        "status": "失败",
                        "reason": "返回空DataFrame",
                        "duration": duration,
                        "data_count": 0
                    }
                    logger.error(f"接口返回空数据: {stock_code}")
                else:
                    result = {
                        "stock_code": stock_code,
                        "period": period,
                        "status": "成功",
                        "reason": "",
                        "duration": duration,
                        "data_count": len(df),
                        "columns": list(df.columns)
                    }
                    logger.info(f"成功获取数据: {stock_code}, 共{len(df)}条记录, 耗时{duration}秒")
                    # 打印前几行数据用于验证
                    logger.info(f"数据预览:\n{df.head()}")
                
            except Exception as e:
                end_time = time.time()
                duration = round(end_time - start_time, 2)
                result = {
                    "stock_code": stock_code,
                    "period": period,
                    "status": "异常",
                    "reason": str(e),
                    "duration": duration,
                    "data_count": 0
                }
                logger.error(f"接口调用异常: {stock_code}, 错误: {str(e)}")
            
            results.append(result)
            # 避免频繁请求
            time.sleep(1)
        
        return {
            "api_name": "stock_zh_a_minute",
            "results": results
        }
        
    except Exception as e:
        logger.error(f"分时数据测试整体失败: {str(e)}")
        return {
            "api_name": "stock_zh_a_minute",
            "status": "失败",
            "reason": str(e)
        }

def test_stock_history_api():
    """测试历史数据获取接口"""
    logger.info("开始测试历史数据获取接口 stock_zh_a_daily")
    
    try:
        # 测试几个不同的股票代码
        test_stocks = ["sh600000", "sz000001"]
        
        results = []
        for stock_code in test_stocks:
            logger.info(f"测试股票: {stock_code}")
            start_time = time.time()
            
            try:
                # 获取最近30天的日线数据
                df = ak.stock_zh_a_daily(
                    symbol=stock_code,
                    adjust="qfq"  # 前复权
                )
                
                end_time = time.time()
                duration = round(end_time - start_time, 2)
                
                if df is None:
                    result = {
                        "stock_code": stock_code,
                        "status": "失败",
                        "reason": "返回None",
                        "duration": duration,
                        "data_count": 0
                    }
                    logger.error(f"接口返回None: {stock_code}")
                elif df.empty:
                    result = {
                        "stock_code": stock_code,
                        "status": "失败",
                        "reason": "返回空DataFrame",
                        "duration": duration,
                        "data_count": 0
                    }
                    logger.error(f"接口返回空数据: {stock_code}")
                else:
                    # 获取最近30条记录
                    recent_df = df.tail(30)
                    result = {
                        "stock_code": stock_code,
                        "status": "成功",
                        "reason": "",
                        "duration": duration,
                        "total_data_count": len(df),
                        "recent_data_count": len(recent_df),
                        "columns": list(df.columns)
                    }
                    logger.info(f"成功获取历史数据: {stock_code}, 共{len(df)}条记录, 耗时{duration}秒")
                    # 打印最近几行数据用于验证
                    logger.info(f"最近数据预览:\n{recent_df.tail()}")
                
            except Exception as e:
                end_time = time.time()
                duration = round(end_time - start_time, 2)
                result = {
                    "stock_code": stock_code,
                    "status": "异常",
                    "reason": str(e),
                    "duration": duration,
                    "data_count": 0
                }
                logger.error(f"接口调用异常: {stock_code}, 错误: {str(e)}")
            
            results.append(result)
            # 避免频繁请求
            time.sleep(1)
        
        return {
            "api_name": "stock_zh_a_daily",
            "results": results
        }
        
    except Exception as e:
        logger.error(f"历史数据测试整体失败: {str(e)}")
        return {
            "api_name": "stock_zh_a_daily",
            "status": "失败",
            "reason": str(e)
        }

def test_stock_spot_api():
    """测试实时行情接口"""
    logger.info("开始测试实时行情接口 stock_zh_a_spot")
    
    try:
        start_time = time.time()
        
        try:
            df = ak.stock_zh_a_spot()
            
            end_time = time.time()
            duration = round(end_time - start_time, 2)
            
            if df is None:
                result = {
                    "status": "失败",
                    "reason": "返回None",
                    "duration": duration,
                    "data_count": 0
                }
                logger.error("实时行情接口返回None")
            elif df.empty:
                result = {
                    "status": "失败",
                    "reason": "返回空DataFrame",
                    "duration": duration,
                    "data_count": 0
                }
                logger.error("实时行情接口返回空数据")
            else:
                result = {
                    "status": "成功",
                    "reason": "",
                    "duration": duration,
                    "data_count": len(df),
                    "columns": list(df.columns)
                }
                logger.info(f"成功获取实时行情数据，共{len(df)}只股票, 耗时{duration}秒")
                # 打印前几行数据用于验证
                logger.info(f"数据预览:\n{df.head()}")
                
                # 检查一些特定股票
                test_codes = ["sh600000", "sz000001"]
                for code in test_codes:
                    if code in df['代码'].values:
                        stock_info = df[df['代码'] == code]
                        logger.info(f"找到股票 {code}: {stock_info[['代码', '名称', '最新价']].iloc[0].to_dict()}")
                    else:
                        logger.warning(f"未找到股票: {code}")
                
        except Exception as e:
            end_time = time.time()
            duration = round(end_time - start_time, 2)
            result = {
                "status": "异常",
                "reason": str(e),
                "duration": duration,
                "data_count": 0
            }
            logger.error(f"实时行情接口调用异常: {str(e)}")
        
        return {
            "api_name": "stock_zh_a_spot",
            "result": result
        }
        
    except Exception as e:
        logger.error(f"实时行情测试整体失败: {str(e)}")
        return {
            "api_name": "stock_zh_a_spot",
            "status": "失败",
            "reason": str(e)
        }

def main():
    """主函数"""
    logger.info(f"开始测试akshare接口，当前akshare版本: {ak.__version__}")
    start_time = time.time()
    
    # 测试各个接口
    minute_result = test_stock_minute_api()
    history_result = test_stock_history_api()
    spot_result = test_stock_spot_api()
    
    # 汇总结果
    summary = {
        "timestamp": datetime.now().isoformat(),
        "akshare_version": ak.__version__,
        "test_duration": round(time.time() - start_time, 2),
        "apis": [minute_result, history_result, spot_result]
    }
    
    # 打印汇总结果
    logger.info("\n========== 测试结果汇总 ==========")
    logger.info(f"测试时间: {summary['timestamp']}")
    logger.info(f"akshare版本: {summary['akshare_version']}")
    logger.info(f"总测试耗时: {summary['test_duration']}秒")
    
    for api in summary['apis']:
        logger.info(f"\n接口: {api['api_name']}")
        if 'status' in api and api['status'] == '失败':
            logger.error(f"  状态: {api['status']}")
            logger.error(f"  原因: {api['reason']}")
        else:
            if 'results' in api:
                for result in api['results']:
                    logger.info(f"  股票: {result['stock_code']}")
                    if 'period' in result:
                        logger.info(f"  周期: {result['period']}分钟")
                    logger.info(f"  状态: {result['status']}")
                    if result['status'] != '成功':
                        logger.error(f"    原因: {result['reason']}")
                    logger.info(f"  耗时: {result['duration']}秒")
                    logger.info(f"  数据量: {result['data_count'] if 'data_count' in result else 0}")
            elif 'result' in api:
                logger.info(f"  状态: {api['result']['status']}")
                if api['result']['status'] != '成功':
                    logger.error(f"  原因: {api['result']['reason']}")
                logger.info(f"  耗时: {api['result']['duration']}秒")
                logger.info(f"  数据量: {api['result']['data_count']}")
    
    logger.info("\n========== 测试完成 ==========")
    
    # 分析整体可用性
    all_success = True
    for api in summary['apis']:
        if 'status' in api and api['status'] == '失败':
            all_success = False
        elif 'results' in api:
            for result in api['results']:
                if result['status'] != '成功':
                    all_success = False
        elif 'result' in api:
            if api['result']['status'] != '成功':
                all_success = False
    
    if all_success:
        logger.info("\n🎉 所有接口测试通过！")
    else:
        logger.warning("\n⚠️ 部分接口测试失败，请检查网络连接和akshare版本。")

if __name__ == "__main__":
    main()