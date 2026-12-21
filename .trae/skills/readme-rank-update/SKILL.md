---
name: readme-rank-update
description: 更新 OpenGithubs README 的榜单数据与作者热门推荐表格。当用户要求刷新日榜、周榜、月榜数据，按 PR 新增推荐条目，补充项目标签或调整推荐时间时使用。不用于其他 README 内容改动。
---

# README 榜单与作者推荐更新

只改 `README.md` 的两个区域：`> 一、**榜单数据**` 表格、`🏆 **作者热门推荐**` 表格。其他章节不动。

## 你需要提供什么

| 场景 | 最少输入 | 自动补齐，无需提供 |
|---|---|---|
| 更新榜单 | 一句"更新榜单数据" | 期次日期、三个榜各前三、项目地址、8-10 字描述、更新日期、三榜各自是否到更新日、推荐列表最新数量 |
| 新增作者推荐 | PR 链接，可多个 | 作者、推荐时间、项目地址、项目名、简介、标签、排序位置 |
| 只更新单个榜 | 指明 日榜/周榜/月榜 | 其余榜单保持原样 |

可选补充（不提供则用默认）：指定期次日期、希望强调的描述角度、标签偏好、是否覆盖已有标签。

默认约定：不说明就三榜都检查；日榜每次刷新，周榜看是否到周一，月榜看是否到 1 号；不说明标签就按"标签规则"自动判定；描述一律压到 8-10 个中文字。

## 数据源与更新节奏

| 用途 | 地址 | 更新节奏 |
|---|---|---|
| 日榜 | https://github.com/discoverhubgroup/product-daily-rank | 每天 1 次 |
| 周榜 | https://github.com/discoverhubgroup/product-weekly-rank | 每周一 1 次 |
| 月榜 | https://github.com/discoverhubgroup/product-monthly-rank | 每月 1 号 1 次 |
| 用户推荐 PR | https://github.com/OpenGithubs/weekly/pulls | 实时 |

节奏的含义：只有到了更新日才可能出新一期。周榜在周中、月榜在月中通常没有新数据，此时保留 README 原值即可，不要为了"每天都变"而改动。脚本会直接给出期次是否已是最新。

## 步骤 0 — 先同步仓库（必做）

改动任何数据前，先拉取远端最新内容，避免覆盖别人刚合并的推荐条目：

```bash
git -C /opt/projects/OpenGithubs pull --rebase --autostash
```

- 工作区有未提交改动时靠 `--autostash` 自动暂存与恢复，不会丢内容。
- 出现冲突立即停下，报告冲突文件，不要自己硬解。
- 拉取后重新读一遍 `README.md` 再改，行号与已有条目可能已变化。

## 步骤 1 — 榜单数据表格

1. 取数（一条命令拿全三榜，输出期次、节奏、是否最新、前三、简介线索）：

```bash
bash scripts/github_info.sh rank all      # 或 rank daily / rank weekly / rank monthly
TOP_N=5 bash scripts/github_info.sh rank daily   # 需要更多名次时
```

2. 将标题行日期改为今天，格式 `> 一、**榜单数据**(更新于YYYY-MM-DD)`。
3. 三行榜单按节奏处理，表格结构保持不变：

```
| 榜单 | 🥇 | 🥈 | 🥉 |
|---|---|---|---|
| 📅 [日榜](https://discoverhub.cn/trend/github/rank?type=3) | ... | ... | ... |
| 🗓 [周榜](https://discoverhub.cn/trend/github/rank?type=5) | ... | ... | ... |
| 🗓 [月榜](https://discoverhub.cn/trend/github/rank?type=6) | ... | ... | ... |
```

4. 每个单元格格式 `[项目名](仓库地址) 描述`，描述 **8-10 个中文字**，只写用途，不写宣传语。脚本"简介"列为空时，用 `bash scripts/github_info.sh repo <owner/name>` 的 description 或 WebFetch 项目页压缩成 8-10 字。
5. 项目名取仓库名（如 `ACE-Music-V1-Flash`），与链接文字一致。
6. 脚本提示 `已是最新` 的榜，内容以仓库最新一期为准；提示"落后"的榜说明已过更新日，仍取仓库现有最新一期，并在回复中说明。
7. 未到更新日（如非周一的周榜、非 1 号的月榜）且仓库没有新一期时，保留原内容，不强行改动。

## 步骤 2 — 作者热门推荐表格

1. 从用户给的 PR 链接读取推荐文件（`/pull/<n>/files`），提取项目名、仓库地址、简介、作者。
2. 取 PR 时间并换算北京时间（脚本已做 UTC+8）：

```bash
bash scripts/github_info.sh pr OpenGithubs/weekly 377 370 368
```

3. 用 `created(UTC+8)` 的日期作为**推荐时间**，不要用 merge 时间。
4. 按推荐时间倒序插入，同一天按 PR 号倒序。
5. 行格式（照抄现有行，勿改结构）：

```
| YYYY-MM-DD | <img src="https://github.com/<作者>.png?size=24" width="24" height="24" alt="<作者>" /> [<作者>](https://github.com/<作者>) ([#<PR>](https://github.com/OpenGithubs/weekly/pull/<PR>)) | <项目名，约10字> | [<项目名>](<仓库地址>) <标签> | <一句话简介> |
```

6. 项目名 8-12 字概括定位；简介一句话，说清"是什么 + 解决什么问题"。
7. 表格上方说明行固定为：

```
📅 本榜单按月展示，每月1号重新累积，每天至少推荐1位作者。
```

## 步骤 3 — 推荐列表数量同步

第 15 行链接文字里的数量要跟着源文件走，不要手写死：

```bash
bash scripts/github_info.sh count
# 输出示例：用户推荐项目列表 (127个)
```

- 数据来源：`https://github.com/OpenGithubs/weekly/blob/main/recommedlist-Readme.md` 的标题 `## 二、用户推荐项目列表 (N个)`。
- 把 README 写成 `➡️ [用户推荐项目列表 (N个)](源链接)`，链接指向同一地址，只改数字。
- 脚本失败（网络问题）时，用 WebFetch 取源文件标题确认；仍失败则保留原数字并说明。

## 标签规则

标签定义见 README 第 21 行。先查星数与创建时间，再按下列判断，**没有明确依据就不加**。

| 标签 | 依据 |
|---|---|
| 🔥 人气推荐 | 3k+ 星或社区热度明显高 |
| 💥 爆款推荐 | 短期爆发式传播 |
| 🚀 趋势推荐 | 新建 1-2 个月内快速增长（如一周涨数百星） |
| ⭐ 高星推荐 | 1 万+ 星 |
| 👍 值得推荐 | 实用、稳定发版，星数中等 |
| ✨ 宝藏推荐 | 星数低（<100）但垂直场景价值高 |

可在同一个单元格叠加 2 个，如 `🚀⭐`；语义不成立的不要凑。

## 辅助脚本

`scripts/github_info.sh` 三种模式：

```bash
bash scripts/github_info.sh rank all|daily|weekly|monthly   # 期次 + 更新节奏 + 是否最新 + 前三
bash scripts/github_info.sh count                          # 用户推荐项目列表总数 (N个)
bash scripts/github_info.sh repo owner/name [...]           # stars、created_at、description
bash scripts/github_info.sh pr owner/repo <pr_number> [...]  # created/merged(UTC+8)、作者、标题
```

`scripts/parse_rank.py` 由 rank 模式内部调用，也可单独使用：`python3 scripts/parse_rank.py weekly 3`（自动拉取）；README 文本走 stdin 时同样适用。榜单正文经 `raw.githubusercontent.com` 读取，不受 API 限流；`repo`/`pr` 模式走 API，有 `GITHUB_TOKEN` 时自动带上。

## 回复用户时的输出

1. 先给变更摘要表：期次/推荐时间、项目、新增或改动内容。
2. 列出自动补的标签及依据（星数、增速）。
3. 列出未改动项和原因（如榜单未发新期、项目无明确标签）。
4. 不给完整 diff，不贴整张表。

## 收尾检查

- 榜单表格日期已更新，日/周/月三行均为各自最新一期前三，描述为 8-10 字。
- 第 15 行推荐列表数量与源文件标题的 (N个) 一致。
- 更新节奏已遵守：日榜每天、周榜周一、月榜每月 1 号；未到更新日的榜未被强改。
- 新增行按 PR 提交时间倒序，头像 URL、PR 链接与作者名一致。
- 标签与星数/增速吻合，无依据的不加。
- 未触碰 README 其他章节。
