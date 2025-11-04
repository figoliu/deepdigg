# 数据源配置管理模块

import os
import yaml
from typing import Optional, Dict, Any


class DataSourceConfig:
    """
    数据源配置类，用于管理API调用的配置参数
    
    根据data-model.md中的定义，实现数据源配置管理
    """
    
    def __init__(self, api_type='baostock', timeout=30, retry_count=3, 
                 retry_delay=2, adjustflag=3, cache_enabled=True, cache_ttl=300):
        """
        初始化数据源配置
        
        参数:
            api_type (str): API类型，支持'baostock'或'akshare'
            timeout (int): API请求超时时间（秒）
            retry_count (int): 请求失败重试次数
            retry_delay (int): 重试间隔（秒）
            adjustflag (int): 复权类型（1:后复权, 2:前复权, 3:不复权）
            cache_enabled (bool): 是否启用缓存
            cache_ttl (int): 缓存有效期（秒）
        
        异常:
            ValueError: 当参数值不符合约束条件时抛出
        """
        # 参数验证
        if api_type not in ['baostock', 'akshare']:
            raise ValueError("api_type必须为'baostock'或'akshare'")
        
        if timeout <= 0:
            raise ValueError("timeout必须大于0")
        
        if retry_count < 0 or retry_count > 10:
            raise ValueError("retry_count必须在0-10之间")
        
        if retry_delay <= 0:
            raise ValueError("retry_delay必须大于0")
        
        if adjustflag not in [1, 2, 3]:
            raise ValueError("adjustflag必须为1、2或3")
        
        # 设置属性
        self.api_type = api_type
        self.timeout = timeout
        self.retry_count = retry_count
        self.retry_delay = retry_delay
        self.adjustflag = adjustflag
        self.cache_enabled = cache_enabled
        self.cache_ttl = cache_ttl
    
    def to_dict(self):
        """
        将配置转换为字典格式
        
        返回:
            dict: 配置字典
        """
        return {
            'api_type': self.api_type,
            'timeout': self.timeout,
            'retry_count': self.retry_count,
            'retry_delay': self.retry_delay,
            'adjustflag': self.adjustflag,
            'cache_enabled': self.cache_enabled,
            'cache_ttl': self.cache_ttl
        }
    
    @classmethod
    def from_dict(cls, config_dict: Dict[str, Any]) -> 'DataSourceConfig':
        """
        从字典创建配置实例
        
        参数:
            config_dict (dict): 配置字典
            
        返回:
            DataSourceConfig: 配置实例
        """
        return cls(**config_dict)
    
    @classmethod
    def from_yaml(cls, file_path: str) -> 'DataSourceConfig':
        """
        从YAML文件加载配置
        
        参数:
            file_path (str): YAML文件路径
            
        返回:
            DataSourceConfig: 配置实例
            
        异常:
            FileNotFoundError: 文件不存在时抛出
            yaml.YAMLError: YAML解析错误时抛出
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            config_dict = yaml.safe_load(f)
        return cls.from_dict(config_dict)
    
    @classmethod
    def from_env(cls) -> 'DataSourceConfig':
        """
        从环境变量加载配置
        
        返回:
            DataSourceConfig: 配置实例
        """
        # 从环境变量读取配置，如果不存在则使用默认值
        config_dict = {
            'api_type': os.getenv('ASTOCK_API_TYPE', 'baostock'),
            'timeout': int(os.getenv('ASTOCK_TIMEOUT', '30')),
            'retry_count': int(os.getenv('ASTOCK_RETRY_COUNT', '3')),
            'retry_delay': int(os.getenv('ASTOCK_RETRY_DELAY', '2')),
            'adjustflag': int(os.getenv('ASTOCK_ADJUSTFLAG', '3')),
            'cache_enabled': os.getenv('ASTOCK_CACHE_ENABLED', 'true').lower() == 'true',
            'cache_ttl': int(os.getenv('ASTOCK_CACHE_TTL', '300'))
        }
        return cls(**config_dict)
    
    def to_yaml(self, file_path: str) -> None:
        """
        将配置保存到YAML文件
        
        参数:
            file_path (str): YAML文件路径
        """
        with open(file_path, 'w', encoding='utf-8') as f:
            yaml.dump(self.to_dict(), f, default_flow_style=False, allow_unicode=True)


def get_default_config() -> DataSourceConfig:
    """
    获取默认配置
    
    返回:
        DataSourceConfig: 默认配置实例
    """
    return DataSourceConfig()


def load_config(config_path: Optional[str] = None) -> DataSourceConfig:
    """
    加载配置的工厂函数
    按优先级从高到低：
    1. 指定的配置文件
    2. 环境变量
    3. 默认配置
    
    参数:
        config_path (str, optional): 配置文件路径
        
    返回:
        DataSourceConfig: 配置实例
    """
    if config_path and os.path.exists(config_path):
        try:
            return DataSourceConfig.from_yaml(config_path)
        except Exception as e:
            print(f"从配置文件加载失败: {e}，尝试从环境变量加载")
    
    try:
        return DataSourceConfig.from_env()
    except Exception as e:
        print(f"从环境变量加载失败: {e}，使用默认配置")
    
    return get_default_config()
    
    def validate(self):
        """
        验证配置的有效性
        
        返回:
            bool: 配置是否有效
        """
        try:
            # 重新验证所有参数
            self.__init__(**self.to_dict())
            return True
        except ValueError:
            return False