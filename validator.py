# -*- coding: utf-8 -*-

import asyncio
import aiohttp
from typing import List, Dict
import config


class IPValidator:

    def __init__(self, timeout: int = config.VALIDATE_TIMEOUT):
        self.timeout = timeout
        self.validate_url = config.VALIDATE_URL
    async def validate_single(self, session: aiohttp.ClientSession, ip_info: Dict) -> Dict:
        
        proxy = ip_info['proxy']
        proxy_url = f"http://{proxy}"

        try:
            async with session.get(
                self.validate_url,
                proxy=proxy_url,
                timeout=aiohttp.ClientTimeout(total=self.timeout),
                ssl=False
            ) as response:
                if response.status == 200:
                    ip_info['status'] = 'valid'
                    ip_info['response_time'] = response.headers.get('X-Response-Time', 'N/A')
                    return ip_info
        except asyncio.TimeoutError:
            ip_info['status'] = 'timeout'
        except Exception as e:
            ip_info['status'] = 'invalid'
            ip_info['error'] = str(e)

        return None

    async def validate_batch(self, ip_list: List[Dict], max_concurrent: int = config.MAX_CONCURRENT) -> List[Dict]:
        valid_ips = []
        semaphore = asyncio.Semaphore(max_concurrent)

        async def validate_with_semaphore(session, ip_info):
            async with semaphore:
                return await self.validate_single(session, ip_info)

        connector = aiohttp.TCPConnector(limit=max_concurrent, ssl=False)
        async with aiohttp.ClientSession(connector=connector) as session:
            tasks = [validate_with_semaphore(session, ip_info) for ip_info in ip_list]

            total = len(tasks)
            completed = 0

            for coro in asyncio.as_completed(tasks):
                result = await coro
                completed += 1

                if result:
                    valid_ips.append(result)
                    print(f"[OK] [{completed}/{total}] {result['proxy']} - 可用")
                else:
                    print(f"[X] [{completed}/{total}] - 不可用", end='\r')

        return valid_ips

    def validate(self, ip_list: List[Dict]) -> List[Dict]:
        """验证IP列表（同步接口）"""
        return asyncio.run(self.validate_batch(ip_list))
