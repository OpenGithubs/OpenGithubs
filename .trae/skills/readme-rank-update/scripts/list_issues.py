#!/usr/bin/env python3
"""列出榜单仓库最近的期次，供 README「Github 期刊速览」生成链接。

用法:
    python3 list_issues.py daily [7]
    python3 list_issues.py weekly [6]
    python3 list_issues.py monthly [6]

输出每行: <标签>\t<当期链接>
标签为 daily/weekly 的 MM-DD，monthly 的 MM月。
monthly 从「上月」开始往前取，不包含当月（当月未结束）。
"""

import datetime
import json
import os
import re
import sys
import urllib.request

REPOS = {
    "daily": "OpenGithubs/github-daily-rank",
    "weekly": "OpenGithubs/github-weekly-rank",
    "monthly": "OpenGithubs/github-monthly-rank",
}
DEFAULT_N = {"daily": 7, "weekly": 6, "monthly": 6}


def fetch(path):
    url = "https://api.github.com/repos/%s" % path
    headers = {"User-Agent": "readme-rank-update", "Accept": "application/vnd.github+json"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = "Bearer %s" % token
    last = None
    for _ in range(3):
        try:
            req = urllib.request.Request(url, headers=headers)
            return json.load(urllib.request.urlopen(req, timeout=20))
        except Exception as exc:
            last = exc
    return {"__error__": str(last)}


def list_files(repo, path):
    """返回目录下的 .md 文件名；API 限流时回退到网页目录列表。"""
    data = fetch("%s/contents/%s" % (repo, path))
    if isinstance(data, list):
        return [i["name"] for i in data if i["name"].endswith(".md")]
    # 回退：抓 tree 页面里内嵌的文件名
    url = "https://github.com/%s/tree/main/%s" % (repo, path)
    req = urllib.request.Request(url, headers={"User-Agent": "readme-rank-update"})
    html = urllib.request.urlopen(req, timeout=25).read().decode("utf-8", "replace")
    return sorted(set(re.findall(r'"name":"([^"]+\.md)"', html)))


def prev_month(day):
    return (day.replace(day=1) - datetime.timedelta(days=1))


def main():
    kind = sys.argv[1] if len(sys.argv) > 1 else "daily"
    if kind not in REPOS:
        sys.exit("用法: list_issues.py daily|weekly|monthly [N]")
    n = int(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_N[kind]
    repo = REPOS[kind]
    today = datetime.date.today()
    picked = []

    if kind in ("daily", "weekly"):
        # 往前翻 3 个月即可覆盖 7 天 / 6 周
        cursor = today
        for _ in range(3):
            for name in list_files(repo, "%d/%02d" % (cursor.year, cursor.month)):
                m = re.match(r"^(\d{4})(\d{2})(\d{2})\.md$", name)
                if m:
                    d = datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
                    url = "https://github.com/%s/blob/main/%d/%02d/%s" % (
                        repo, d.year, d.month, name)
                    picked.append((d, url))
            cursor = prev_month(cursor)
        picked.sort(reverse=True)
        for d, url in picked[:n]:
            print("%s\t%s" % (d.strftime("%m-%d"), url))
    else:
        # 从「上月」开始往前取，跳过当月
        cursor = prev_month(today)
        year_cache = {}
        while len(picked) < n:
            y = cursor.year
            if y not in year_cache:
                year_cache[y] = list_files(repo, str(y))
            name = "%02d.md" % cursor.month
            if name in year_cache[y]:
                picked.append((cursor, "https://github.com/%s/blob/main/%d/%s" % (repo, y, name)))
            cursor = prev_month(cursor)
        for d, url in picked:
            print("%s月\t%s" % (d.strftime("%m"), url))


if __name__ == "__main__":
    main()
