# -*- coding: utf-8 -*-
"""
IP采集器模块
"""

import re
import time
import requests
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
from typing import List, Dict
import config


class IPCollector:
    """IP采集器基类"""

    def __init__(self):
        self.ua = UserAgent()
        self.session = requests.Session()

    def get_headers(self):
        """获取随机请求头"""
        headers = config.HEADERS.copy()
        headers['User-Agent'] = self.ua.random
        return headers

    def extract_ips_from_text(self, text: str) -> List[Dict[str, str]]:
        """从文本中提取IP:端口"""
        pattern = r'(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}):(\d+)'
        matches = re.findall(pattern, text)
        return [{'ip': ip, 'port': port, 'proxy': f'{ip}:{port}'} for ip, port in matches]

    def extract_ips_from_html(self, html: str) -> List[Dict[str, str]]:
        """从HTML中提取IP:端口"""
        soup = BeautifulSoup(html, 'lxml')
        ips = []

        # 通用表格解析
        tables = soup.find_all('table')
        for table in tables:
            rows = table.find_all('tr')[1:]  # 跳过表头
            for row in rows:
                cols = row.find_all('td')
                if len(cols) >= 2:
                    ip_text = cols[0].get_text(strip=True)
                    port_text = cols[1].get_text(strip=True)

                    # 验证IP格式
                    if re.match(r'^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$', ip_text) and port_text.isdigit():
                        ips.append({
                            'ip': ip_text,
                            'port': port_text,
                            'proxy': f'{ip_text}:{port_text}'
                        })

        # 如果表格解析失败，尝试正则提取
        if not ips:
            ips = self.extract_ips_from_text(html)

        return ips

    def fetch_url(self, url: str, retries: int = config.MAX_RETRIES) -> str:
        """获取URL内容"""
        for attempt in range(retries):
            try:
                response = self.session.get(
                    url,
                    headers=self.get_headers(),
                    timeout=10
                )
                response.raise_for_status()
                response.encoding = response.apparent_encoding
                return response.text
            except Exception as e:
                if attempt == retries - 1:
                    print(f"[ERROR] 获取失败 {url}: {e}")
                    return ''
                time.sleep(config.RETRY_DELAY)
        return ''

    def collect_from_source(self, source: Dict) -> List[Dict[str, str]]:
        """从单个源采集IP"""
        all_ips = []
        source_name = source['name']

        print(f"[+] 正在采集: {source_name}")

        if source.get('pages'):
            # 多页采集
            for page in range(1, source['pages'] + 1):
                url = source['url'].format(page)
                content = self.fetch_url(url)
                if content:
                    if source['parser'] == 'html':
                        ips = self.extract_ips_from_html(content)
                    else:
                        ips = self.extract_ips_from_text(content)

                    all_ips.extend(ips)
                    print(f"  [OK] 第{page}页: 获取 {len(ips)} 个IP")
                time.sleep(1)  # 避免请求过快
        else:
            # 单页采集
            content = self.fetch_url(source['url'])
            if content:
                if source['parser'] == 'html':
                    ips = self.extract_ips_from_html(content)
                else:
                    ips = self.extract_ips_from_text(content)

                all_ips.extend(ips)
                print(f"  [OK] 获取 {len(ips)} 个IP")

        return all_ips

    def collect_all(self) -> List[Dict[str, str]]:
        """从所有源采集IP"""
        all_ips = []

        for source in config.PROXY_SOURCES:
            try:
                ips = self.collect_from_source(source)
                all_ips.extend(ips)
            except Exception as e:
                print(f"[ERROR] 采集源 {source['name']} 出错: {e}")

        # 去重
        unique_ips = []
        seen = set()
        for ip_info in all_ips:
            proxy = ip_info['proxy']
            if proxy not in seen:
                seen.add(proxy)
                unique_ips.append(ip_info)

        return unique_ips
