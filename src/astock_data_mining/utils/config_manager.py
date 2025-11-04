"""配置管理器模块，负责处理用户配置和API密钥管理"""

import json
import os
from datetime import datetime
from pathlib import Path

class ConfigManager:
    """配置管理器类"""
    
    def __init__(self):
        """初始化配置管理器"""
        self.config_dir = self._get_config_dir()
        self.config_file = self.config_dir / "config.json"
        self._ensure_config_dir()
        self.config = self._load_config()
    
    def _get_config_dir(self) -> Path:
        """获取配置文件目录"""
        if os.name == 'nt':  # Windows
            return Path(os.path.expandvars('%USERPROFILE%')) / ".astock_data_mining"
        else:  # macOS/Linux
            return Path(os.path.expanduser('~')) / ".astock_data_mining"
    
    def _ensure_config_dir(self):
        """确保配置目录存在"""
        self.config_dir.mkdir(parents=True, exist_ok=True)
        # 确保缓存目录存在
        (self.config_dir / "cache").mkdir(exist_ok=True)
    
    def _load_config(self) -> dict:
        """加载配置文件"""
        if not self.config_file.exists():
            # 返回默认配置
            return self._get_default_config()
        
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            # 如果配置文件损坏，返回默认配置
            return self._get_default_config()
    
    def _get_default_config(self) -> dict:
        """获取默认配置"""
        return {
            "config_id": "default",
            "theme": "dark",
            "default_period": "1分钟",
            "favorite_stocks": ["sh600000", "sz000001"],
            "auto_refresh": True,
            "refresh_interval": 300,
            "api_keys": {
                "deepseek": ""
            },
            "data_source": {
                "use_stock_intraday_em": True,  # 使用stock_intraday_em接口获取当日分时数据
                "akshare_timeout": 10,  # AKShare API超时时间（秒）
                "max_retries": 3  # API调用最大重试次数
            },
            "display": {
                "use_markdown": True,  # 是否使用markdown渲染显示内容
                "markdown_theme": "default"  # markdown渲染主题
            },
            "last_updated": datetime.now().isoformat() + "Z"
        }
    
    def save_config(self):
        """保存配置到文件"""
        self.config["last_updated"] = datetime.now().isoformat() + "Z"
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, ensure_ascii=False, indent=2)
    
    def get(self, key, default=None):
        """获取配置项"""
        return self.config.get(key, default)
    
    def set(self, key, value):
        """设置配置项"""
        self.config[key] = value
        self.save_config()
    
    def has_deepseek_api_key(self) -> bool:
        """检查是否已配置DeepSeek API密钥"""
        api_keys = self.config.get("api_keys", {})
        return "deepseek" in api_keys and api_keys["deepseek"]
    
    def set_deepseek_api_key(self, api_key: str):
        """设置DeepSeek API密钥"""
        if "api_keys" not in self.config:
            self.config["api_keys"] = {}
        self.config["api_keys"]["deepseek"] = api_key
        self.save_config()
    
    def get_deepseek_api_key(self) -> str:
        """获取DeepSeek API密钥"""
        api_keys = self.config.get("api_keys", {})
        return api_keys.get("deepseek", "")
    
    def get_favorite_stocks(self) -> list:
        """获取收藏的股票列表"""
        return self.config.get("favorite_stocks", [])
    
    def add_favorite_stock(self, stock_code: str):
        """添加收藏的股票"""
        if "favorite_stocks" not in self.config:
            self.config["favorite_stocks"] = []
        if stock_code not in self.config["favorite_stocks"]:
            self.config["favorite_stocks"].append(stock_code)
            self.save_config()
    
    def remove_favorite_stock(self, stock_code: str):
        """移除收藏的股票"""
        if "favorite_stocks" in self.config and stock_code in self.config["favorite_stocks"]:
            self.config["favorite_stocks"].remove(stock_code)
            self.save_config()
    
    def get_display_config(self) -> dict:
        """获取显示配置"""
        return self.config.get("display", {"use_markdown": True, "markdown_theme": "default"})
    
    def set_markdown_enabled(self, enabled: bool):
        """设置是否启用markdown渲染"""
        if "display" not in self.config:
            self.config["display"] = {}
        self.config["display"]["use_markdown"] = enabled
        self.save_config()
    
    def is_markdown_enabled(self) -> bool:
        """检查是否启用了markdown渲染"""
        display_config = self.get_display_config()
        return display_config.get("use_markdown", True)