#!/usr/bin/env python3
"""解析 discoverhub 榜单仓库 README，输出期次、更新节奏与前 N 名（默认前三）。

数据来源（均为 GitHub 仓库，README 为榜单正文）:
    日榜 https://github.com/discoverhubgroup/product-daily-rank     前三名
    周榜 https://github.com/discoverhubgroup/product-weekly-rank    前三名
    月榜 https://github.com/discoverhubgroup/product-monthly-rank   前三名

更新节奏：日榜每天 1 次，周榜每周一 1 次，月榜每月 1 号 1 次。

用法:
    python3 parse_rank.py [daily|weekly|monthly] [top_n]        # 自动拉取
    curl ...readme | python3 parse_rank.py [board] [top_n]      # README 走 stdin
"""

import datetime
import os
import re
import sys
import urllib.request

SOURCES = {
    "daily": "https://github.com/discoverhubgroup/product-daily-rank",
    "weekly": "https://github.com/discoverhubgroup/product-weekly-rank",
    "monthly": "https://github.com/discoverhubgroup/product-monthly-rank",
}

CADENCE = {
    "daily": "每天1次",
    "weekly": "每周一1次",
    "monthly": "每月1号1次",
}

board = "daily"
top_n = 3
for arg in sys.argv[1:]:
    if arg in SOURCES:
        board = arg
    elif arg.isdigit():
        top_n = int(arg)

text = sys.stdin.buffer.read().decode("utf-8", "replace")
if not text.strip() or text.lstrip().startswith("404: Not Found"):
    repo = SOURCES[board].split("github.com/")[1]
    urls = [
        "https://raw.githubusercontent.com/%s/HEAD/README.md" % repo,
        "https://api.github.com/repos/%s/readme" % repo,
    ]
    last = None
    for url in urls:
        for _ in range(2):
            headers = {"User-Agent": "readme-rank-update", "Accept": "application/vnd.github.raw"}
            token = os.environ.get("GITHUB_TOKEN")
            if token:
                headers["Authorization"] = "Bearer %s" % token
            req = urllib.request.Request(url, headers=headers)
            try:
                text = urllib.request.urlopen(req, timeout=15).read().decode("utf-8")
                break
            except Exception as exc:
                last = exc
                text = ""
        if text.strip() and not text.lstrip().startswith("404: Not Found"):
            break
    if not text.strip() or text.lstrip().startswith("404: Not Found"):
        sys.exit("ERROR: 未取到 %s 的 README（%s）" % (SOURCES[board], last))

label = CADENCE[board]
edition = re.search(r"^##\s+(\d{4}\.\d{2}\.\d{2})\s+最佳产品", text, re.M)
if not edition:
    print("来源 %s | 期次 未识别 | 更新节奏 %s" % (SOURCES[board], label))
else:
    ed = datetime.date(*map(int, edition.group(1).split(".")))
    today = datetime.date.today()
    if board == "daily":
        expected = today
    elif board == "weekly":
        expected = today - datetime.timedelta(days=today.weekday())
    else:
        expected = today.replace(day=1)
    state = "已是最新" if ed >= expected else "最新期次应为 %s，当前落后 %d 天" % (
        expected.strftime("%Y.%m.%d"), (expected - ed).days)
    print("来源 %s | 期次 %s | 更新节奏 %s | %s" % (
        SOURCES[board], edition.group(1), label, state))

# 排行榜表格：| 1 | [owner/repo](url) | 4.6k | 🔺1834 |
rows = re.findall(
    r"^\|\s*(\d+)\s*\|\s*\[([^\]]+)\]\((https://github\.com/[^)\s]+)\)\s*"
    r"\|\s*([^|]+?)\s*\|\s*[^|]*?([\d.]+k?)\s*\|\s*$",
    text,
    re.M,
)

# 项目详情标题：## 1.Xbox Series 转 Windows D3D12 兼容层源码:larp 16.4k⭐
details = {}
for m in re.finditer(r"^##\s+(\d+)\.(.+?):\s*\S+\s+[\d.]+k?⭐", text, re.M):
    details[int(m.group(1))] = m.group(2).strip()

seen = set()
n = 0
for rank, name, url, stars, growth in rows:
    key = (int(rank), name)
    if key in seen:
        continue
    seen.add(key)
    n += 1
    print("%s\t%s\t%s\t%s\t%s\t%s" % (
        rank, name, stars.strip(), "🔺" + growth.strip(),
        details.get(int(rank), ""), url))
    if n >= top_n:
        break
