# IP代理采集工具

一个功能完整的Python IP代理采集和验证工具，支持从多个免费代理网站采集IP，并自动验证其可用性。

## 功能特性

✅ **多源采集** - 从多个免费代理网站采集IP  
✅ **异步验证** - 高并发异步验证IP可用性  
✅ **多格式输出** - 支持JSON、CSV、TXT格式  
✅ **去重处理** - 自动去除重复IP  
✅ **美观界面** - 使用Rich库提供美观的命令行界面  
✅ **灵活配置** - 可自定义采集源和验证参数  

## 安装依赖

```bash
pip install -r requirements.txt
```

## 快速开始

### 基本使用

```bash
# 采集并验证IP
python main.py

# 跳过验证（只采集不验证）
python main.py --skip-validation

# 指定输出格式
python main.py --format json txt

# 自定义预览数量
python main.py --display-limit 20
```

## 文件说明

```
├── main.py           # 主程序入口
├── config.py         # 配置文件
├── collectors.py     # IP采集模块
├── validator.py      # IP验证模块
├── requirements.txt  # 依赖包列表
├── README.md         # 说明文档
└── output/           # 输出目录（自动创建）
    ├── proxies_20260825_120000.json
    ├── proxies_20260825_120000.txt
    └── proxies_20260825_120000.csv
```

## 配置说明

在 `config.py` 中可以自定义：

### 采集源配置

```python
PROXY_SOURCES = [
    {
        'name': '源名称',
        'url': '采集URL（支持{}占位符用于分页）',
        'parser': 'html' 或 'text',  # 解析方式
        'pages': 3  # 可选，采集页数
    }
]
```

### 验证配置

```python
VALIDATE_TIMEOUT = 5      # 验证超时时间（秒）
VALIDATE_URL = 'http://httpbin.org/ip'  # 验证目标URL
MAX_CONCURRENT = 50       # 最大并发验证数
```

### 输出配置

```python
OUTPUT_DIR = 'output'     # 输出目录
OUTPUT_FORMATS = ['json', 'txt', 'csv']  # 默认输出格式
```

## 输出格式

### JSON格式
```json
[
  {
    "ip": "192.168.1.1",
    "port": "8080",
    "proxy": "192.168.1.1:8080",
    "status": "valid"
  }
]
```

### TXT格式
```
192.168.1.1:8080
192.168.1.2:3128
```

### CSV格式
```csv
ip,port,proxy,status
192.168.1.1,8080,192.168.1.1:8080,valid
```

## 高级用法

### 添加自定义采集源

编辑 `config.py`，在 `PROXY_SOURCES` 列表中添加新的采集源：

```python
{
    'name': '自定义源',
    'url': 'https://example.com/proxy/page/{}/',
    'parser': 'html',
    'pages': 5
}
```

### 自定义验证逻辑

修改 `validator.py` 中的 `validate_single` 方法，可以自定义验证逻辑。

### 调整并发数

根据网络环境和机器性能，可以在 `config.py` 中调整 `MAX_CONCURRENT` 参数：

```python
MAX_CONCURRENT = 100  # 增加并发数以提高速度
```

## 注意事项

⚠️ **使用建议**
- 请遵守目标网站的robots.txt协议
- 合理设置请求频率，避免给目标网站造成压力
- 免费代理IP质量参差不齐，建议验证后使用
- 代理IP可用性会随时间变化，建议定期更新

⚠️ **常见问题**
- 如果采集失败，可能是目标网站结构变化，需要更新解析逻辑
- 验证速度慢可以增加 `MAX_CONCURRENT` 或使用 `--skip-validation` 跳过验证
- 输出为空可能是所有IP都验证失败，可以尝试不同的采集源

## 命令行参数

```
usage: main.py [-h] [--skip-validation] [--format {json,txt,csv} [{json,txt,csv} ...]] [--display-limit DISPLAY_LIMIT]

IP代理采集工具

optional arguments:
  -h, --help            显示帮助信息
  --skip-validation     跳过IP验证步骤
  --format {json,txt,csv} [{json,txt,csv} ...]
                        输出格式 (默认: json txt csv)
  --display-limit DISPLAY_LIMIT
                        预览显示的IP数量 (默认: 10)
```

## 示例输出

```
╔═══════════════════════════════════╗
║   IP代理采集工具 v1.0            ║
╚═══════════════════════════════════╝

========== 开始采集IP ==========

📡 正在采集: 66ip
  ✓ 获取 100 个IP
📡 正在采集: kuaidaili
  ✓ 第1页: 获取 15 个IP
  ✓ 第2页: 获取 15 个IP
  ✓ 第3页: 获取 15 个IP

✓ 采集完成，共获取 145 个IP

========== 开始验证IP ==========

✓ [145/145] 验证完成，有效IP: 23/145

========== 采集结果预览 ==========

┏━━━━━━┳━━━━━━━━━━━━━━━┳━━━━━━━┳━━━━━━━━━━━━━━━━━━━┓
┃ 序号 ┃ IP地址         ┃ 端口  ┃ 代理地址           ┃
┡━━━━━━╇━━━━━━━━━━━━━━━╇━━━━━━━╇━━━━━━━━━━━━━━━━━━━┩
│  1   │ 192.168.1.1    │ 8080  │ 192.168.1.1:8080   │
│  2   │ 192.168.1.2    │ 3128  │ 192.168.1.2:3128   │
└──────┴────────────────┴───────┴────────────────────┘

========== 保存结果 ==========

💾 JSON文件已保存: output\proxies_20260825_120000.json
💾 TXT文件已保存: output\proxies_20260825_120000.txt
💾 CSV文件已保存: output\proxies_20260825_120000.csv

✅ 全部完成！共获取 23 个可用IP
```

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request！
