---
name: coding-plan-screenshot
description: 批量截图国内外 AI Coding Plan 定价页面。当用户需要对比各家 Coding Plan（如火山方舟、智谱、MiniMax、Kimi、MiMo、京东云、腾讯云、讯飞星辰、阿里云百炼等）的价格、套餐、额度时使用此 skill。支持自动处理需要交互的页面（点击标签切换、滚动加载）和需要登录的页面（自动降级为网页搜索获取定价信息）。
version: 1.0.0
---

# Coding Plan 定价页面批量截图

批量截图国内外主流 AI Coding Plan 平台的定价页面，自动处理交互和登录限制。

## 支持的平台

| 平台 | URL | 交互方式 | 备注 |
|------|-----|---------|------|
| 火山方舟 | https://www.volcengine.com/activity/codingplan | 直接截图 | |
| 智谱 GLM | https://docs.bigmodel.cn/cn/coding-plan/overview | 直接截图 | 增加等待时间，支持重试 |
| Kimi | https://www.kimi.com/membership/pricing | 点击"连续包月"标签 | |
| MiMo | https://platform.xiaomimimo.com/token-plan | 点击"连续包月"标签 | |
| MiniMax | https://platform.minimaxi.com/subscribe/token-plan?tab=individual__monthly | 滚动加载 + 大视口 | 内部滚动容器 |
| 京东云 | https://joybuilder-console.jdcloud.com/system/subscribe/list?tab=codingPlan | 需登录 | 降级搜索 |
| 腾讯云 | https://console.cloud.tencent.com/tokenhub/codingplan | 需登录 | 降级搜索 |
| 讯飞星辰 | https://www.xfyun.cn/doc/spark/CodingPlan.html | 直接截图 | 文档页面，无需登录 |
| 阿里云百炼 | https://bailian.console.aliyun.com/cn-beijing?tab=doc#/doc/?type=model&url=3005961 | 直接截图 | 文档页面，无需登录 |

### 需登录平台的文档 URL（用于获取详细定价信息）

京东云和腾讯云需要登录才能查看定价页面，可通过以下公开文档获取定价详情：

| 平台 | 文档 URL | 说明 |
|------|---------|------|
| 京东云 | https://docs.jdcloud.com/cn/jdaip/Quickstart | 快速入门 |
| 京东云 | https://docs.jdcloud.com/cn/jdaip/PackageOverview | 套餐详情 |
| 腾讯云 | https://cloud.tencent.com/document/product/1823/130092 | Coding Plan 概述 |
| 腾讯云 | https://cloud.tencent.com/document/product/1823/130103 | 套餐详情 |

## 使用方法

### 方式一：一键全量截图

运行主脚本，自动处理所有平台：

```bash
python <skill-path>/scripts/screenshot_all.py --output <输出目录>
```

### 方式二：单平台截图

```bash
python <skill-path>/scripts/screenshot_all.py --platform <平台名> --output <输出目录>
```

支持的平台名：`volcengine`, `zhipu`, `kimi`, `mimo`, `minimax`, `jdcloud`, `tencent`, `xfyun`, `aliyun`, `all`

### 方式三：仅搜索需登录平台的定价

```bash
python <skill-path>/scripts/search_pricing.py --platforms jdcloud,tencent,xfyun --output <输出目录>
```

## 输出

- 截图文件：`{timestamp}_{平台名}.png`
- 定价汇总（搜索模式）：`{timestamp}_pricing_summary.md`

## 各平台支持模型（2026年7月更新）

### 京东云
- DeepSeek-V3.2
- GLM-5
- GLM-4.7
- MiniMax-M2.5
- Kimi-K2.5
- Kimi-K2-Turbo
- Qwen3-Coder
- 等近50款模型（JoyBuilder 平台已集成）

### 腾讯云
| 模型 | model 参数值 | 备注 |
|------|-------------|------|
| Auto | tc-code-latest | 自动匹配最优模型 |
| Tencent HY 2.0 Instruct | hunyuan-2.0-instruct | 2026-06-22 下线 |
| Tencent HY 2.0 Turbo | hunyuan-2.0-turbo | |
| GLM-5 | glm-5 | |
| Kimi-K2.5 | kimi-k2.5 | 高峰时段可能限频 |
| MiniMax-M2.5 | minimax-m2.5 | |
| Hunyuan-T1 | hunyuan-t1 | |
| Hunyuan-TurboS | hunyuan-turbos | |

### 讯飞星辰
| 套餐 | 支持模型 |
|------|---------|
| 无忧版 | Qwen3.5-35B-A3B、GLM-4.7-Flash 等基础模型 |
| 专业版 | GLM-5、MiniMax-M2.5、Kimi-K2.5、DeepSeek-V3.2、GLM-4.7-Flash、Qwen3.5-35B-A3B、Qwen3-Coder-Next-FP8、Qwen3.5-397B-A17B |
| 高效版 | 专业版全部 + GLM-5.1、GLM-5.2、DeepSeek-V4-Pro |

> 更新于 2026-06-29：高效版新增 GLM-5.2 和 DeepSeek-V4-Pro

## 技术细节

### Windows 编码兼容

脚本自动设置 `PYTHONIOENCODING=utf-8` 环境变量，并重新配置 stdout/stderr 编码，确保在 Windows 下正常显示中文和 emoji 字符。

### 页面加载重试机制

对于可能加载不稳定的页面（如智谱），支持配置重试次数：
- 默认重试 0 次（不重试）
- 可通过 `retry` 参数配置最大重试次数
- 重试前会检查截图文件大小，过小（<10KB）视为加载失败
- 重试间隔 2 秒

### 内部滚动容器处理

MiniMax 等平台使用内部 `overflow:auto` 容器而非页面级滚动。脚本通过以下方式处理：
1. 逐步增大视口高度（1080→4000px）让页面自然展开
2. 滚动触发懒加载
3. 使用 `full_page=True` 截取完整内容

### 需登录平台的降级策略

当页面需要登录时（检测到登录表单/弹窗），自动降级为：
1. 使用 `web_search` 搜索该平台的公开定价信息
2. 从搜索结果中提取价格、套餐、额度等关键信息
3. 生成 Markdown 格式的定价汇总文档

### 依赖

- Python 3.10+（推荐使用系统 Python，避免虚拟环境编码问题）
- playwright（`pip install playwright && playwright install chromium`）
- Pillow（`pip install Pillow`，用于图片拼接）

### Windows 下的 Python 环境

如果系统有多个 Python 版本，建议使用以下命令确保 playwright 正常工作：
```bash
# 查看 Python 版本和路径
python --version && which python

# 使用正确的 Python 安装 playwright
python -m pip install playwright
python -m playwright install chromium

# 运行脚本时设置编码
PYTHONIOENCODING=utf-8 python scripts/screenshot_all.py --output ./screenshots
```
