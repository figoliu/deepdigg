# 快速入门指南：A股分时数据挖掘桌面应用

## 1. 项目概述

A股分时数据挖掘桌面应用是一款基于PyQt5开发的桌面软件，旨在为用户提供A股分时数据的获取、可视化展示、深度分析和流式反馈功能。应用采用深色主题设计，界面简洁明了，支持通过AKShare API获取实时和历史股票数据，并集成DeepSeek API进行智能数据分析。

## 2. 环境要求

### 2.1 系统要求
- Windows 10/11 64位
- macOS 10.15+ (Catalina及以上)
- Linux (Ubuntu 18.04+/Fedora 30+)

### 2.2 Python环境
- Python 3.9 或更高版本
- pip 20.0 或更高版本
- virtualenv 或 conda (推荐)

### 2.3 依赖项
- PyQt5 >= 5.15.0
- AKShare >= 1.10.0
- Matplotlib >= 3.4.0
- Pandas >= 1.3.0
- Requests >= 2.25.0
- aiohttp >= 3.8.0 (用于异步HTTP请求)

## 3. 安装步骤

### 3.1 使用虚拟环境（推荐）

```bash
# 使用virtualenv创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows
env\Scripts\activate
# macOS/Linux
source venv/bin/activate

# 升级pip
pip install --upgrade pip
```

### 3.2 克隆项目（假设已有代码仓库）

```bash
git clone [repository-url] astock_data_mining
cd astock_data_mining
```

### 3.3 安装依赖

```bash
# 从requirements.txt安装依赖
pip install -r requirements.txt
```

### 3.4 安装应用（开发模式）

```bash
# 以开发模式安装应用
pip install -e .
```

## 4. 配置说明

### 4.1 API密钥配置

应用需要DeepSeek API密钥才能提供深度分析功能。首次运行时，应用会提示用户输入API密钥，或手动创建配置文件：

1. 复制示例配置文件（如果存在）
2. 编辑配置文件，添加API密钥
3. 保存到正确位置

配置文件位置：
- Windows: `%USERPROFILE%\.astock_data_mining\config.json`
- macOS/Linux: `~/.astock_data_mining/config.json`

### 4.2 配置文件示例

```json
{
  "config_id": "default",
  "theme": "dark",
  "default_period": "1分钟",
  "favorite_stocks": ["sh600000", "sz000001"],
  "auto_refresh": true,
  "refresh_interval": 300,
  "api_keys": {
    "deepseek": "YOUR_DEEPSEEK_API_KEY_HERE"  // 请替换为实际API密钥
  },
  "last_updated": "2024-01-01T10:00:00Z"
}
```

## 5. 运行应用

### 5.1 直接运行

```bash
# 从项目根目录运行
python -m astock_data_mining

# 或
python src/main.py
```

### 5.2 作为模块运行（如果已安装）

```bash
astock-data-mining
```

## 6. 基本使用

### 6.1 首次启动

1. 应用启动后，会显示主界面，包含股票搜索框和图表展示区域
2. 如果是首次运行，会提示输入DeepSeek API密钥
3. 密钥验证通过后，即可开始使用应用

### 6.2 查询股票数据

1. 在顶部搜索框中输入股票代码（如"sh600000"）或股票名称
2. 点击搜索按钮或按Enter键
3. 应用将获取该股票的分时数据并在图表区域显示
4. 使用时间周期选择器切换不同的时间粒度（1分钟、5分钟等）

### 6.3 深度分析

1. 获取股票数据后，点击"深度分析"按钮
2. 应用将调用DeepSeek API进行分析，并在右侧面板流式显示分析结果
3. 分析完成后，可以保存或分享分析结果

### 6.4 历史数据对比

1. 获取一支股票的数据后，点击"历史对比"按钮
2. 在弹出的对话框中选择日期范围
3. 应用将加载并显示历史数据，并提供与当前数据的对比视图

## 7. 开发指南

### 7.1 项目结构

```
astock_data_mining/
├── src/                # 源代码
├── tests/              # 测试代码
├── assets/             # 资源文件
├── requirements.txt    # 依赖清单
├── setup.py            # 安装配置
└── README.md           # 项目说明
```

### 7.2 添加新功能

1. 确保了解现有代码结构和模块划分
2. 在相应的模块中添加新功能
3. 为新功能添加单元测试
4. 更新文档

### 7.3 代码风格

- 遵循PEP 8编码规范
- 使用4空格缩进
- 类名使用驼峰命名法
- 函数和变量名使用下划线分隔的小写命名法
- 为所有公共API添加详细的文档字符串

### 7.4 调试技巧

- 使用PyQt5的调试工具查看UI元素
- 利用Python的logging模块进行日志记录
- 使用断点调试分析问题
- 测试API调用时可以使用模拟数据

## 8. 测试

### 8.1 运行单元测试

```bash
# 运行所有单元测试
pytest tests/unit/

# 运行特定的测试文件
pytest tests/unit/test_data.py

# 运行测试并显示覆盖率
pytest --cov=src/ tests/
```

### 8.2 运行集成测试

```bash
# 运行集成测试
pytest tests/integration/
```

### 8.3 性能测试

```bash
# 运行性能测试（如果有）
pytest tests/performance/
```

## 9. 常见问题

### 9.1 API连接问题
- 检查网络连接
- 验证API密钥是否有效
- 检查防火墙设置

### 9.2 数据获取失败
- 确认股票代码是否正确
- 检查AKShare库是否最新版本
- 查看日志文件获取详细错误信息

### 9.3 UI显示问题
- 确保PyQt5版本兼容
- 尝试重置应用配置
- 检查系统主题设置

## 10. 故障排除

- 查看应用日志文件：`~/.astock_data_mining/app.log`
- 检查配置文件是否正确
- 尝试重新安装依赖项
- 对于特定错误，请参考错误消息中的指导

## 11. 联系方式

如有问题或建议，请联系项目维护者：
- 邮箱：[maintainer-email]
- 项目GitHub：[github-url]