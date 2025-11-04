"""日志模块，用于记录应用运行日志"""

import logging
import os
from pathlib import Path
from datetime import datetime

def setup_logger() -> logging.Logger:
    """设置日志记录器"""
    # 创建logger实例
    logger = logging.getLogger("astock_data_mining")
    logger.setLevel(logging.DEBUG)
    
    # 清除已有的处理器
    if logger.handlers:
        logger.handlers.clear()
    
    # 创建控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    
    # 创建文件处理器
    log_file = _get_log_file_path()
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)
    
    # 创建格式化器
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # 为处理器设置格式化器
    console_handler.setFormatter(formatter)
    file_handler.setFormatter(formatter)
    
    # 添加处理器到logger
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    
    return logger

def _get_log_file_path() -> Path:
    """获取日志文件路径"""
    # 获取配置目录
    if os.name == 'nt':  # Windows
        config_dir = Path(os.path.expandvars('%USERPROFILE%')) / ".astock_data_mining"
    else:  # macOS/Linux
        config_dir = Path(os.path.expanduser('~')) / ".astock_data_mining"
    
    # 确保日志目录存在
    log_dir = config_dir / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    
    # 生成日志文件名（按日期）
    today = datetime.now().strftime("%Y-%m-%d")
    log_file = log_dir / f"app_{today}.log"
    
    return log_file