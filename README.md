# 📸 Coding Plan Screenshot

[中文](./README.zh-CN.md) | **English**

Batch screenshot tool for AI Coding Plan pricing pages from major Chinese cloud/AI platforms. Automatically handles interactive elements (tab switching, scroll loading) and gracefully degrades for login-required pages.

## ✨ Features

- **One-click batch screenshots** of 9+ platform pricing pages
- **Auto-interaction**: clicks tabs, scrolls lazy-loaded content, resizes viewports
- **Login detection**: detects login walls and skips gracefully
- **Single or multi-platform**: screenshot all platforms at once, or pick specific ones
- **Full-page capture**: captures entire scrollable content, not just the viewport

## 🖥️ Supported Platforms

| Platform | URL | Interaction | Notes |
|----------|-----|-------------|-------|
| Volcengine (火山方舟) | https://www.volcengine.com/activity/codingplan | Direct screenshot | |
| Zhipu GLM (智谱) | https://docs.bigmodel.cn/cn/coding-plan/overview | Direct screenshot | Extended wait + retry on failure |
| Kimi | https://www.kimi.com/membership/pricing | Click "连续包月" tab | |
| MiMo | https://platform.xiaomimimo.com/token-plan | Click "连续包月" tab | |
| MiniMax | https://platform.minimaxi.com/subscribe/token-plan?tab=individual__monthly | Scroll + large viewport | Internal scroll container |
| JD Cloud (京东云) | https://joybuilder-console.jdcloud.com/system/subscribe/list?tab=codingPlan | Login required | Degrades to web search |
| Tencent Cloud (腾讯云) | https://console.cloud.tencent.com/tokenhub/codingplan | Login required | Degrades to web search |
| iFlytek Xingchen (讯飞星辰) | https://www.xfyun.cn/doc/spark/CodingPlan.html | Direct screenshot | Documentation page, no login needed |
| Alibaba Cloud Bailian (阿里云百炼) | https://bailian.console.aliyun.com/cn-beijing?tab=doc#/doc/?type=model&url=3005961 | Direct screenshot | Documentation page, no login needed |

### Documentation URLs for Login-Required Platforms

JD Cloud and Tencent Cloud require login to view pricing pages. You can access pricing details from these public documentation pages:

| Platform | Documentation URL | Description |
|----------|-------------------|-------------|
| JD Cloud | https://docs.jdcloud.com/cn/jdaip/Quickstart | Quick start guide |
| JD Cloud | https://docs.jdcloud.com/cn/jdaip/PackageOverview | Package details |
| Tencent Cloud | https://cloud.tencent.com/document/product/1823/130092 | Coding Plan overview |
| Tencent Cloud | https://cloud.tencent.com/document/product/1823/130103 | Package details |

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- [Playwright](https://playwright.dev/python/): `pip install playwright && playwright install chromium`
- [Pillow](https://python-pillow.org/): `pip install Pillow` (for image stitching)

### Usage

**Screenshot all platforms:**

```bash
python scripts/screenshot_all.py --output ./screenshots
```

**Screenshot a specific platform:**

```bash
python scripts/screenshot_all.py --platform kimi --output ./screenshots
```

**Screenshot multiple platforms:**

```bash
python scripts/screenshot_all.py --platform volcengine,zhipu,minimax --output ./screenshots
```

Available platform keys: `volcengine`, `zhipu`, `kimi`, `mimo`, `minimax`, `jdcloud`, `tencent`, `xfyun`, `aliyun`, `all`

**Search pricing for login-required platforms:**

```bash
python scripts/search_pricing.py --platforms jdcloud,tencent,xfyun --output ./output
```

Available search platform keys: `jdcloud`, `tencent`, `xfyun`, `aliyun`

### Output

- Screenshot files: `{timestamp}_{platform_name}.png`
- Pricing summary (search mode): `{timestamp}_pricing_summary.md`

## 🔧 Technical Details

### Windows Encoding Compatibility

The script automatically sets `PYTHONIOENCODING=utf-8` and reconfigures stdout/stderr encoding to ensure Chinese characters and emoji display correctly on Windows.

### Page Load Retry Mechanism

For pages that may load unstably (e.g., Zhipu), a retry count can be configured:
- Default: 0 retries (no retry)
- Configurable via the `retry` parameter per platform
- Screenshots smaller than 10KB are treated as failed loads and trigger a retry
- 2-second delay between retries

### Internal Scroll Container Handling

Platforms like MiniMax use internal `overflow:auto` containers instead of page-level scrolling. The script handles this by:

1. Gradually increasing viewport height (1080→4000px) to let the page expand naturally
2. Scrolling to trigger lazy-loaded content
3. Using `full_page=True` to capture the complete content

### Login-Required Degradation Strategy

When a page requires login (detected via login form/popup), the script automatically degrades to:

1. Using `web_search` to search for publicly available pricing information
2. Extracting key details (prices, plans, quotas) from search results
3. Generating a Markdown-formatted pricing summary document

## 📋 Supported Models per Platform (Updated 2026-07)

### JD Cloud
- DeepSeek-V3.2, GLM-5, GLM-4.7, MiniMax-M2.5, Kimi-K2.5, Kimi-K2-Turbo, Qwen3-Coder, and ~50 more models (via JoyBuilder platform)

### Tencent Cloud
| Model | model param | Notes |
|-------|------------|-------|
| Auto | tc-code-latest | Auto-selects optimal model |
| Tencent HY 2.0 Instruct | hunyuan-2.0-instruct | Retired 2026-06-22 |
| Tencent HY 2.0 Turbo | hunyuan-2.0-turbo | |
| GLM-5 | glm-5 | |
| Kimi-K2.5 | kimi-k2.5 | May be rate-limited during peak hours |
| MiniMax-M2.5 | minimax-m2.5 | |
| Hunyuan-T1 | hunyuan-t1 | |
| Hunyuan-TurboS | hunyuan-turbos | |

### iFlytek Xingchen
| Plan | Supported Models |
|------|-----------------|
| Worry-Free (无忧版) | Qwen3.5-35B-A3B, GLM-4.7-Flash, and other basic models |
| Professional (专业版) | GLM-5, MiniMax-M2.5, Kimi-K2.5, DeepSeek-V3.2, GLM-4.7-Flash, Qwen3.5-35B-A3B, Qwen3-Coder-Next-FP8, Qwen3.5-397B-A17B |
| High-Efficiency (高效版) | All Professional models + GLM-5.1, GLM-5.2, DeepSeek-V4-Pro |

> Updated 2026-06-29: High-Efficiency plan now includes GLM-5.2 and DeepSeek-V4-Pro

## 📁 Project Structure

```
coding-plan-screenshot/
├── README.md                  # This file (English)
├── README.zh-CN.md            # Chinese documentation
├── SKILL.md                   # Skill metadata (Chinese)
├── scripts/
│   ├── screenshot_all.py      # Main screenshot script
│   └── search_pricing.py      # Pricing search script for login-required platforms
├── .gitignore
└── LICENSE
```

## 📄 License

MIT License — feel free to use, modify, and distribute.
