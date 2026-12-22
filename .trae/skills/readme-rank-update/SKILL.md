---
name: readme-rank-update
description: 更新 OpenGithubs README 的期刊速览、榜单数据与作者热门推荐。当用户要求刷新日更/周更/月更期刊链接、刷新日榜周榜月榜、按 PR 新增推荐条目、补充项目标签或调整推荐时间时使用。不用于其他 README 内容改动。
---

# README 期刊、榜单与作者推荐更新

只改 `README.md` 这四处，其余章节不动：

1. `> 一、**Github 开源趋势速览**` 表格（日更 / 周更 / 月更）
2. `> 二、**社区榜单数据**` 表格与「更新于」日期
3. `> 三、**🫵推荐你的开源项目**` 里的推荐列表数量
4. `🏆 **作者热门推荐**` 表格

## 你需要提供什么

| 场景 | 最少输入 | 自动补齐，无需提供 |
|---|---|---|
| 全部更新 | 一句"更新 README" | 期刊期次与链接、三榜各前三、描述、数量、标签 |
| 更新期刊 | 一句"更新期刊" | 日刊近 7 期、周刊近 6 周、月刊近 6 个月的日期与链接 |
| 更新榜单 | 一句"更新榜单数据" | 期次日期、三榜各前三、项目地址、8-10 字描述、更新日期 |
| 新增作者推荐 | PR 链接，可多个 | 作者、推荐时间、项目地址、项目名、简介、标签、排序位置 |

可选补充（不提供则用默认）：指定期次日期、描述角度、标签偏好、是否覆盖已有标签。

默认约定：不说明就四处都检查并按节奏刷新；不说明标签就按「标签规则」判定；描述一律压到 8-10 个中文字。**只要改动 README，就必须顺带执行步骤 3 同步推荐列表数量**，即使你只点名了日刊、日榜或某几个 PR。

## 数据源与更新节奏

| 用途 | 地址 | 更新节奏 |
|---|---|---|
| 期刊·日刊 | https://github.com/OpenGithubs/github-daily-rank | 每天 1 次 |
| 期刊·周刊 | https://github.com/OpenGithubs/github-weekly-rank | 每周一 1 次 |
| 期刊·月刊 | https://github.com/OpenGithubs/github-monthly-rank | 每月 1 号 1 次 |
| 社区日榜 | https://github.com/discoverhubgroup/product-daily-rank | 每天 1 次 |
| 社区周榜 | https://github.com/discoverhubgroup/product-weekly-rank | 每周一 1 次 |
| 社区月榜 | https://github.com/discoverhubgroup/product-monthly-rank | 每月 1 号 1 次 |
| 用户推荐 PR | https://github.com/OpenGithubs/weekly/pulls | 实时 |

节奏的含义：只有到了更新日才可能出新一期。没出新一期时保留 README 原值，不要为了"每天都变"而改动。

## 步骤 0 — 先同步仓库（必做）

```bash
git -C /opt/projects/OpenGithubs pull --rebase --autostash
```

- 工作区有未提交改动时自动暂存与恢复，不会丢内容。
- 出现冲突立即停下，报告冲突文件，不要自己硬解。
- 拉取后重新读 `README.md` 再改，行号可能已变化。

## 步骤 1 — Github 期刊速览（日更 / 周更 / 月更）

一条命令取回三类期刊的近期期次（已按日期倒序）：

```bash
bash scripts/github_info.sh issues daily 7     # 日刊近 7 期
bash scripts/github_info.sh issues weekly 6    # 周刊近 6 周
bash scripts/github_info.sh issues monthly 6   # 月刊近 6 个月（不含当月）
```

输出每行 `MM-DD<TAB>当期链接`（月刊为 `MM月`），直接拼进表格即可。表格结构固定：

```markdown
| 类型 | 展示时间 | 日期速览 |
|---|---|---|
| 📅 [Github日刊](https://github.com/OpenGithubs/github-daily-rank) | 近 7 天 | [`12-20`](链接) [`12-19`](链接) … |
| 🗓 [Github周刊](https://github.com/OpenGithubs/github-weekly-rank) | 近 6 周 | [`12-21`](链接) … |
| 🗓 [Github月刊](https://github.com/OpenGithubs/github-monthly-rank) | 近 6 个月 | [`11月`](链接) … |
```

规则：

1. 类型列固定写 `Github日刊 / Github周刊 / Github月刊`，链接指向仓库首页，不带目录和文件名。
2. 日期用反引号包住再套链接，渲染成等宽小标签：`` [`12-20`](url) ``；期刊之间用空格分隔，不用 `·`。
3. 日刊取**最近已发布的 7 期**（当天未发布就不补，不写未来日期）。
4. 周刊取最近 6 期；跨月时链接自动落到上一个月目录。
5. 月刊从**上月**开始往前取 6 期，**不含当月**（当月未结束、数据不完整）。
6. 展示时间列固定为 `近 7 天` / `近 6 周` / `近 6 个月`。
7. 脚本取不到数据时，用 WebFetch 打开对应仓库目录核对文件名；仍失败则保留原链接并在回复中说明。

## 步骤 2 — 社区榜单数据表格

1. 取数：

```bash
bash scripts/github_info.sh rank all      # 或 rank daily / rank weekly / rank monthly
TOP_N=5 bash scripts/github_info.sh rank daily   # 需要更多名次时
```

2. 把标题行日期改为今天：`> 二、**社区榜单数据**(更新于YYYY-MM-DD)`。
3. 三行榜单按节奏处理，表格结构保持不变：

```
| 榜单 | 🥇 | 🥈 | 🥉 |
|---|---|---|---|
| 📅 [日榜](https://discoverhub.cn/trend/github/rank?type=3) | ... | ... | ... |
| 🗓 [周榜](https://discoverhub.cn/trend/github/rank?type=5) | ... | ... | ... |
| 🗓 [月榜](https://discoverhub.cn/trend/github/rank?type=6) | ... | ... | ... |
```

4. 每个单元格格式 `[项目名](仓库地址) 描述`，描述 **8-10 个中文字**，只写用途，不写宣传语。脚本「简介」列为空时，用 `repo` 模式的 description 或 WebFetch 项目页压缩。
5. 项目名取仓库名（如 `ACE-Music-V1-Flash`），与链接文字一致。
6. 提示 `已是最新` 的榜以仓库最新一期为准；提示「落后」的榜仍取现有最新一期，并在回复中说明。
7. 未到更新日且仓库没有新一期时，保留原内容。

## 步骤 3 — 推荐列表数量（每次必做）

无论本次只更新期刊、只更新榜单还是只加 PR，都要跑一次，数量随源文件实时变化：

```bash
bash scripts/github_info.sh count        # 输出示例：用户推荐项目列表 (137个)
```

- 数量来自 `recommedlist-Readme.md` 标题 `## 二、用户推荐项目列表 (N个)`，与 README 现有数字不同就改成新值。
- README 写成 `➡️ [用户推荐项目列表 (N个)](源链接)`，只改数字，链接不动。
- 取不到时用 WebFetch 核对标题；仍失败保留原数字并在回复中说明「数量未同步」。

## 步骤 4 — 作者热门推荐表格

1. 从 PR 链接读取推荐文件（`/pull/<n>/files`），提取项目名、仓库地址、简介、作者。
2. 取 PR 时间（脚本已转北京时间）：

```bash
bash scripts/github_info.sh pr OpenGithubs/weekly 377 370 368
```

3. 用 `created(UTC+8)` 的日期作为**推荐时间**，不用 merge 时间。
4. 按推荐时间倒序插入，同一天按 PR 号倒序。
5. 行格式（照抄现有行，勿改结构）：

```
| YYYY-MM-DD | <img src="https://github.com/<作者>.png?size=24" width="24" height="24" alt="<作者>" /> [<作者>](https://github.com/<作者>) ([#<PR>](https://github.com/OpenGithubs/weekly/pull/<PR>)) | <项目名，约10字> | [<项目名>](<仓库地址>) <标签> | <一句话简介> |
```

6. 项目名 8-12 字概括定位；简介一句话，说清"是什么 + 解决什么问题"。
7. 表格上方说明行固定为：

```
📅 本榜单滚动展示近 30 天的作者推荐，每天至少推荐 1 位作者。
```

8. 榜单是**近 30 天滚动窗口**：每次更新时计算截止日（今天减 30 天），把推荐时间早于截止日的行删掉，只保留窗口内的条目。

## 标签规则

标签图例见 README 的「标签:」行。先查星数与创建时间，再按下表判断，**没有明确依据就不加**。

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

```bash
bash scripts/github_info.sh issues daily|weekly|monthly [N]   # 期刊近期期次 + 当期链接
bash scripts/github_info.sh rank all|daily|weekly|monthly      # 期次 + 更新节奏 + 是否最新 + 前三
bash scripts/github_info.sh count                              # 用户推荐项目列表总数
bash scripts/github_info.sh repo owner/name [...]               # stars、created_at、description
bash scripts/github_info.sh pr owner/repo <pr_number> [...]     # created/merged(UTC+8)、作者、标题
```

- `scripts/parse_rank.py`：解析社区榜单 README，`rank` 模式内部调用，也可 `python3 scripts/parse_rank.py weekly 3` 单独用。
- `scripts/list_issues.py`：列出期刊仓库的期次文件，`issues` 模式内部调用；API 限流时自动回退到网页目录列表。
- 有 `GITHUB_TOKEN` 环境变量时自动带上，减少限流。

## 回复用户时的输出

1. 先给变更摘要表：期刊期次、榜单名次、推荐时间与项目。
2. 列出自动补的标签及依据（星数、增速）。
3. 列出未改动项和原因（未发新期、项目无明确标签）。
4. 不给完整 diff，不贴整张表。

## 收尾检查

- 期刊表三类链接均可用，日刊无未来日期，月刊不含当月。
- 榜单「更新于」为今天，日/周/月三行均为各自最新一期前三，描述 8-10 字。
- 推荐列表数量是本次 `count` 跑出的最新值，不是上次留下的旧数字。
- 新增推荐行按 PR 提交时间倒序，头像 URL、PR 链接与作者名一致。
- 推荐表只保留近 30 天条目，超出窗口的行已删除。
- 标签与星数/增速吻合，无依据的不加。
- 未触碰 README 其他章节。
