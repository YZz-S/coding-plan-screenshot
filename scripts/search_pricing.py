#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
搜索需登录平台的 Coding Plan 定价信息。

由于京东云、腾讯云、讯飞星辰等平台需要登录才能查看详细定价，
此脚本通过搜索公开文档获取定价信息。

使用方法：
    python search_pricing.py --platforms jdcloud,tencent,xfyun --output <输出目录>
"""

import argparse
import os
import sys
from datetime import datetime
from pathlib import Path

# 设置标准输出编码为 UTF-8
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

# 各平台的文档 URL 和搜索关键词
PLATFORM_CONFIG = {
    "jdcloud": {
        "name": "京东云",
        "doc_urls": [
            "https://docs.jdcloud.com/cn/jdaip/Quickstart",
            "https://docs.jdcloud.com/cn/jdaip/PackageOverview",
        ],
        "search_queries": [
            "京东云 Coding Plan 定价 套餐 额度 2026",
            "京东云 JoyBuilder Coding Plan 价格 模型",
        ],
    },
    "tencent": {
        "name": "腾讯云",
        "doc_urls": [
            "https://cloud.tencent.com/document/product/1823/130092",
            "https://cloud.tencent.com/document/product/1823/130103",
        ],
        "search_queries": [
            "腾讯云 Coding Plan 定价 套餐 额度 2026",
            "腾讯云 大模型 Coding Plan 价格 模型",
        ],
    },
    "xfyun": {
        "name": "讯飞星辰",
        "doc_urls": [
            "https://www.xfyun.cn/doc/spark/CodingPlan.html",
        ],
        "search_queries": [
            "讯飞星辰 Coding Plan 定价 套餐 额度 2026",
            "讯飞星辰 MaaS Coding Plan 价格 模型",
        ],
    },
    "aliyun": {
        "name": "阿里云百炼",
        "doc_urls": [
            "https://bailian.console.aliyun.com/cn-beijing?tab=doc#/doc/?type=model&url=3005961",
        ],
        "search_queries": [
            "阿里云百炼 Coding Plan 定价 套餐 额度 2026",
            "阿里云 百炼 Coding Plan 价格 模型",
        ],
    },
}


def generate_search_script(platforms: list[str], output_dir: str) -> tuple[str, str]:
    """
    生成搜索脚本内容，供 Agent 执行。
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = os.path.join(output_dir, f"{timestamp}_pricing_search.md")

    lines = [
        "# Coding Plan 定价搜索任务",
        "",
        "请使用 `web_search` 工具搜索以下平台的最新定价信息：",
        "",
    ]

    for platform_key in platforms:
        if platform_key not in PLATFORM_CONFIG:
            print(f"⚠️ 未知平台: {platform_key}，跳过")
            continue

        config = PLATFORM_CONFIG[platform_key]
        lines.append(f"## {config['name']}")
        lines.append("")
        lines.append("**文档 URL（供参考）**：")
        for url in config["doc_urls"]:
            lines.append(f"- {url}")
        lines.append("")
        lines.append("**搜索关键词**：")
        for query in config["search_queries"]:
            lines.append(f"- `{query}`")
        lines.append("")
        lines.append("**需要获取的信息**：")
        lines.append("- 套餐名称和价格")
        lines.append("- 用量限制（请求次数/Token 额度）")
        lines.append("- 支持的模型列表")
        lines.append("- 适配的编程工具")
        lines.append("- 注意事项")
        lines.append("")
        lines.append("---")
        lines.append("")

    lines.append("## 输出要求")
    lines.append("")
    lines.append("搜索完成后，将结果整理为 Markdown 格式，保存到：")
    lines.append(f"`{output_file}`")
    lines.append("")
    lines.append("每个平台使用二级标题（##），包含：")
    lines.append("- 套餐表格（套餐名、价格、用量限制）")
    lines.append("- 支持模型列表")
    lines.append("- API 配置信息（如有）")
    lines.append("- 注意事项")

    return "\n".join(lines), output_file


def main():
    parser = argparse.ArgumentParser(description="搜索需登录平台的 Coding Plan 定价信息")
    parser.add_argument(
        "--platforms",
        type=str,
        default="jdcloud,tencent,xfyun",
        help="要搜索的平台，逗号分隔。可选: jdcloud, tencent, xfyun, aliyun",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=".",
        help="输出目录",
    )
    parser.add_argument(
        "--list-platforms",
        action="store_true",
        help="列出所有支持的平台",
    )

    args = parser.parse_args()

    if args.list_platforms:
        print("支持的平台：")
        for key, config in PLATFORM_CONFIG.items():
            print(f"  {key}: {config['name']}")
        return

    platforms = [p.strip() for p in args.platforms.split(",")]
    output_dir = args.output
    os.makedirs(output_dir, exist_ok=True)

    script_content, output_file = generate_search_script(platforms, output_dir)

    print(script_content)
    print(f"\n✅ 搜索任务已生成，结果将保存到: {output_file}")


if __name__ == "__main__":
    main()
