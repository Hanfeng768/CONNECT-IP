# -*- coding: utf-8 -*-
"""
配置文件
"""

# 采集源配置
PROXY_SOURCES = [
    {
        'name': '66ip',
        'url': 'http://www.66ip.cn/mo.php?sxb=&tqsl=100&port=&export=&ktip=&sxa=&submit=%CC%E1++%C8%A1&textarea=',
        'parser': 'text'
    },
    {
        'name': 'kuaidaili',
        'url': 'https://www.kuaidaili.com/free/inha/{}/',
        'parser': 'html',
        'pages': 3
    },
    {
        'name': '89ip',
        'url': 'https://www.89ip.cn/index_{}.html',
        'parser': 'html',
        'pages': 3
    },
]

# 验证配置
VALIDATE_TIMEOUT = 5  # 验证超时时间（秒）
VALIDATE_URL = 'http://httpbin.org/ip'  # 验证目标URL
MAX_CONCURRENT = 50  # 最大并发验证数

# 输出配置
OUTPUT_DIR = 'output'
OUTPUT_FORMATS = ['json', 'txt', 'csv']  # 支持的输出格式

# 请求头配置
HEADERS = {
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
    'Accept-Encoding': 'gzip, deflate',
}

# 重试配置
MAX_RETRIES = 3
RETRY_DELAY = 2
