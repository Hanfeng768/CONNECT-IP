# -*- coding: utf-8 -*-
"""
IP代理采集工具 - 主程序
"""

import os
import sys
import json
import csv
import argparse
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.progress import Progress

import config
from collectors import IPCollector
from validator import IPValidator


console = Console(force_terminal=True, legacy_windows=False)


class IPCrawler:
    """IP采集工具主类"""

    def __init__(self):
        self.collector = IPCollector()
        self.validator = IPValidator()
        self.output_dir = config.OUTPUT_DIR

        # 创建输出目录
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def collect(self) -> list:
        """采集IP"""
        console.print("\n[bold cyan]========== 开始采集IP ==========\n", style="bold")
        ip_list = self.collector.collect_all()
        console.print(f"\n[bold green][OK] 采集完成，共获取 {len(ip_list)} 个IP\n")
        return ip_list

    def validate(self, ip_list: list, skip_validation: bool = False) -> list:
        """验证IP"""
        if skip_validation:
            console.print("[yellow][SKIP] 跳过验证步骤")
            return ip_list

        console.print("\n[bold cyan]========== 开始验证IP ==========\n")
        valid_ips = self.validator.validate(ip_list)
        console.print(f"\n[bold green][OK] 验证完成，有效IP: {len(valid_ips)}/{len(ip_list)}\n")
        return valid_ips

    def save_json(self, ip_list: list, filename: str):
        """保存为JSON格式"""
        filepath = os.path.join(self.output_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(ip_list, f, ensure_ascii=False, indent=2)
        console.print(f"[SAVE] JSON文件已保存: [green]{filepath}")

    def save_txt(self, ip_list: list, filename: str):
        """保存为TXT格式"""
        filepath = os.path.join(self.output_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            for ip_info in ip_list:
                f.write(f"{ip_info['proxy']}\n")
        console.print(f"[SAVE] TXT文件已保存: [green]{filepath}")

    def save_csv(self, ip_list: list, filename: str):
        """保存为CSV格式"""
        filepath = os.path.join(self.output_dir, filename)
        with open(filepath, 'w', encoding='utf-8', newline='') as f:
            if ip_list:
                writer = csv.DictWriter(f, fieldnames=ip_list[0].keys())
                writer.writeheader()
                writer.writerows(ip_list)
        console.print(f"[SAVE] CSV文件已保存: [green]{filepath}")

    def save(self, ip_list: list, formats: list = None):
        """保存结果"""
        if not ip_list:
            console.print("[red]没有可保存的IP")
            return

        if formats is None:
            formats = config.OUTPUT_FORMATS

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

        console.print("\n[bold cyan]========== 保存结果 ==========\n")

        if 'json' in formats:
            self.save_json(ip_list, f'proxies_{timestamp}.json')

        if 'txt' in formats:
            self.save_txt(ip_list, f'proxies_{timestamp}.txt')

        if 'csv' in formats:
            self.save_csv(ip_list, f'proxies_{timestamp}.csv')

    def display_results(self, ip_list: list, limit: int = 10):
        """显示结果"""
        if not ip_list:
            console.print("[red]没有可显示的IP")
            return

        console.print("\n[bold cyan]========== 采集结果预览 ==========\n")

        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("序号", style="dim", width=6)
        table.add_column("IP地址", style="cyan")
        table.add_column("端口", style="green")
        table.add_column("代理地址", style="yellow")

        display_list = ip_list[:limit] if len(ip_list) > limit else ip_list

        for idx, ip_info in enumerate(display_list, 1):
            table.add_row(
                str(idx),
                ip_info['ip'],
                ip_info['port'],
                ip_info['proxy']
            )

        console.print(table)

        if len(ip_list) > limit:
            console.print(f"\n[dim]... 还有 {len(ip_list) - limit} 个IP未显示")

    def run(self, skip_validation: bool = False, output_formats: list = None, display_limit: int = 10):
        """运行采集工具"""
        console.print("\n[bold magenta]" + "="*40)
        console.print("[bold magenta]   IP代理采集工具 v1.0")
        console.print("[bold magenta]" + "="*40 + "\n")

        # 采集
        ip_list = self.collect()

        if not ip_list:
            console.print("[red]未采集到任何IP，程序退出")
            return

        # 验证
        valid_ips = self.validate(ip_list, skip_validation)

        # 显示结果
        self.display_results(valid_ips, limit=display_limit)

        # 保存结果
        self.save(valid_ips, formats=output_formats)

        console.print(f"\n[bold green][DONE] 全部完成！共获取 {len(valid_ips)} 个可用IP\n")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='IP代理采集工具')
    parser.add_argument(
        '--skip-validation',
        action='store_true',
        help='跳过IP验证步骤'
    )
    parser.add_argument(
        '--format',
        nargs='+',
        choices=['json', 'txt', 'csv'],
        default=['json', 'txt', 'csv'],
        help='输出格式 (默认: json txt csv)'
    )
    parser.add_argument(
        '--display-limit',
        type=int,
        default=10,
        help='预览显示的IP数量 (默认: 10)'
    )

    args = parser.parse_args()

    crawler = IPCrawler()
    crawler.run(
        skip_validation=args.skip_validation,
        output_formats=args.format,
        display_limit=args.display_limit
    )


if __name__ == '__main__':
    main()
