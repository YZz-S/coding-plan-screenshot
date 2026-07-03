#!/usr/bin/env python3
"""
Coding Plan 定价页面批量截图工具
用法:
  python screenshot_all.py --output ./screenshots
  python screenshot_all.py --platform kimi --output ./screenshots
  python screenshot_all.py --platform volcengine,zhipu,minimax --output ./screenshots
  
注意: Windows 下需要设置 PYTHONIOENCODING=utf-8 以支持中文和 emoji 输出
"""
import argparse
import os
import sys
import time
from datetime import datetime

# 设置 UTF-8 编码（Windows 兼容）
if sys.platform == "win32":
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("请先安装 playwright: pip install playwright && playwright install chromium")
    sys.exit(1)

# ── 平台配置 ──────────────────────────────────────────────

PLATFORMS = {
    "volcengine": {
        "name": "火山方舟",
        "url": "https://www.volcengine.com/activity/codingplan",
        "wait": 5,
        "actions": [],  # 无需交互
    },
    "zhipu": {
        "name": "智谱",
        "url": "https://docs.bigmodel.cn/cn/coding-plan/overview",
        "wait": 8,  # 增加等待时间，防止页面加载不完全
        "actions": [],
        "retry": 2,  # 失败时重试 2 次
    },
    "kimi": {
        "name": "Kimi",
        "url": "https://www.kimi.com/membership/pricing",
        "wait": 3,
        "actions": [
            {"type": "click", "selectors": ['text="连续包月"', 'button:has-text("连续包月")', 'span:has-text("连续包月")']},
        ],
    },
    "mimo": {
        "name": "MiMo",
        "url": "https://platform.xiaomimimo.com/token-plan",
        "wait": 3,
        "actions": [
            {"type": "click", "selectors": ['text="连续包月"', 'button:has-text("连续包月")', 'span:has-text("连续包月")']},
        ],
    },
    "minimax": {
        "name": "MiniMax",
        "url": "https://platform.minimaxi.com/subscribe/token-plan?tab=individual__monthly",
        "wait": 5,
        "actions": [
            {"type": "scroll_container", "selector": ".min-h-0.h-full", "times": 20, "delta": 400},
            {"type": "resize_viewport", "heights": [1500, 2000, 2500, 3000, 3500, 4000]},
        ],
        "use_full_page": True,
    },
    "jdcloud": {
        "name": "京东云",
        "url": "https://joybuilder-console.jdcloud.com/system/subscribe/list?tab=codingPlan",
        "wait": 5,
        "actions": [],
        "needs_login": True,
    },
    "tencent": {
        "name": "腾讯云",
        "url": "https://console.cloud.tencent.com/tokenhub/codingplan",
        "wait": 5,
        "actions": [],
        "needs_login": True,
    },
    "xfyun": {
        "name": "讯飞星辰",
        "url": "https://www.xfyun.cn/doc/spark/CodingPlan.html",
        "wait": 5,
        "actions": [],
        "needs_login": False,  # 文档页面不需要登录
    },
    "aliyun": {
        "name": "阿里云百炼",
        "url": "https://bailian.console.aliyun.com/cn-beijing?tab=doc#/doc/?type=model&url=3005961",
        "wait": 5,
        "actions": [],
        "needs_login": False,  # 文档页面，无需登录
    },
}

# ── 截图逻辑 ──────────────────────────────────────────────


def detect_login(page, timeout=2000):
    """检测页面是否需要登录"""
    login_indicators = [
        'text="登录"',
        'text="请登录"',
        'text="扫码登录"',
        'text="账号登录"',
        'input[type="password"]',
        '.login-form',
        '#login',
    ]
    for sel in login_indicators:
        try:
            el = page.locator(sel).first
            if el.is_visible(timeout=timeout):
                return True
        except Exception:
            continue
    return False


def execute_action(page, action):
    """执行页面交互动作"""
    atype = action["type"]

    if atype == "click":
        for sel in action.get("selectors", []):
            try:
                el = page.locator(sel).first
                if el.is_visible(timeout=2000):
                    el.click()
                    time.sleep(2)
                    return True
            except Exception:
                continue
        return False

    elif atype == "scroll_container":
        selector = action.get("selector", "body")
        times = action.get("times", 10)
        delta = action.get("delta", 400)
        for _ in range(times):
            page.evaluate(
                f'() => {{ const c = document.querySelector("{selector}"); if(c) c.scrollTop += {delta}; }}'
            )
            time.sleep(0.6)
        time.sleep(2)
        return True

    elif atype == "resize_viewport":
        heights = action.get("heights", [2000, 3000, 4000])
        for h in heights:
            page.set_viewport_size({"width": 1920, "height": h})
            time.sleep(0.5)
        time.sleep(2)
        return True

    elif atype == "scroll_page":
        times = action.get("times", 15)
        delta = action.get("delta", 500)
        for _ in range(times):
            page.mouse.wheel(0, delta)
            time.sleep(0.6)
        time.sleep(2)
        page.evaluate("window.scrollTo(0, 0)")
        time.sleep(1)
        return True

    return False


def screenshot_platform(context, platform_key, config, output_dir, timestamp):
    """截名单个平台"""
    name = config["name"]
    url = config["url"]
    wait_time = config.get("wait", 4)
    actions = config.get("actions", [])
    use_full_page = config.get("use_full_page", True)
    needs_login = config.get("needs_login", False)
    max_retries = config.get("retry", 0)

    print(f"[{name}] 打开 {url}", flush=True)
    
    for attempt in range(max_retries + 1):
        if attempt > 0:
            print(f"  🔄 重试第 {attempt} 次...", flush=True)
            time.sleep(2)  # 重试前等待 2 秒
        
        page = context.new_page()
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=60000)
            time.sleep(wait_time)

            # 检测登录
            if needs_login and detect_login(page):
                print(f"  ⚠️ {name} 需要登录，跳过截图", flush=True)
                return {"platform": platform_key, "name": name, "status": "needs_login"}

            # 执行交互动作
            for action in actions:
                execute_action(page, action)

            # 截图
            filename = f"{timestamp}_{name}.png"
            filepath = os.path.join(output_dir, filename)
            page.screenshot(path=filepath, full_page=use_full_page, timeout=120000)
            size_kb = os.path.getsize(filepath) // 1024
            
            # 检查截图文件大小，如果太小可能是空白页面
            if size_kb < 10 and attempt < max_retries:
                print(f"  ⚠️ 截图文件过小 ({size_kb}KB)，可能是空白页面", flush=True)
                page.close()
                continue
            
            print(f"  ✅ {filename} ({size_kb}KB)", flush=True)
            return {"platform": platform_key, "name": name, "status": "ok", "file": filename, "size_kb": size_kb}

        except Exception as e:
            if attempt < max_retries:
                print(f"  ⚠️ 截图失败: {e}", flush=True)
                page.close()
                continue
            else:
                print(f"  ❌ 失败: {e}", flush=True)
                return {"platform": platform_key, "name": name, "status": "error", "error": str(e)}
        finally:
            page.close()
    
    return {"platform": platform_key, "name": name, "status": "error", "error": "重试次数已用完"}


def main():
    parser = argparse.ArgumentParser(description="Coding Plan 定价页面批量截图")
    parser.add_argument("--output", "-o", default=".", help="输出目录")
    parser.add_argument("--platform", "-p", default="all", help="平台名（逗号分隔）或 all")
    args = parser.parse_args()

    os.makedirs(args.output, exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    # 解析平台列表
    if args.platform == "all":
        platform_keys = list(PLATFORMS.keys())
    else:
        platform_keys = [p.strip() for p in args.platform.split(",")]
        for pk in platform_keys:
            if pk not in PLATFORMS:
                print(f"未知平台: {pk}，可选: {', '.join(PLATFORMS.keys())}")
                sys.exit(1)

    print(f"准备截图 {len(platform_keys)} 个平台: {', '.join(platform_keys)}\n")

    results = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(viewport={"width": 1920, "height": 1080}, locale="zh-CN")

        for pk in platform_keys:
            config = PLATFORMS[pk]
            result = screenshot_platform(ctx, pk, config, args.output, timestamp)
            results.append(result)
            print()

        browser.close()

    # 汇总
    ok = [r for r in results if r["status"] == "ok"]
    skipped = [r for r in results if r["status"] == "needs_login"]
    failed = [r for r in results if r["status"] == "error"]

    print("=" * 50)
    print(f"完成: {len(ok)} 成功, {len(skipped)} 需登录, {len(failed)} 失败")
    if skipped:
        print(f"需登录平台: {', '.join(r['name'] for r in skipped)}")
        print("提示: 运行 search_pricing.py 获取这些平台的公开定价信息")
    if failed:
        for r in failed:
            print(f"  {r['name']}: {r.get('error', '未知错误')}")


if __name__ == "__main__":
    main()
