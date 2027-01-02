#!/usr/bin/env bash
# 查询仓库与 PR 元数据，用于 README 榜单/推荐更新。
# 用法:
#   bash github_info.sh repo owner/name [owner/name ...]
#   bash github_info.sh pr owner/repo <pr_number> [<pr_number> ...]
set -u

CURL_OPTS=(--connect-timeout 10 --max-time 30 --retry 2 --retry-delay 1 -s)
if [ -n "${GITHUB_TOKEN:-}" ]; then
  api() {
    curl "${CURL_OPTS[@]}" -H "Authorization: Bearer ${GITHUB_TOKEN}" -H "Accept: application/vnd.github+json" "https://api.github.com/$1"
  }
  api_raw() {
    curl "${CURL_OPTS[@]}" -H "Authorization: Bearer ${GITHUB_TOKEN}" "https://raw.githubusercontent.com/$1/HEAD/README.md"
  }
else
  api() {
    curl "${CURL_OPTS[@]}" -H "Accept: application/vnd.github+json" "https://api.github.com/$1"
  }
  api_raw() {
    curl "${CURL_OPTS[@]}" "https://raw.githubusercontent.com/$1/HEAD/README.md"
  }
fi

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

mode="${1:-}"
shift || true

case "$mode" in
  issues)
    python3 "$script_dir/list_issues.py" "$@"
    ;;
  count)
    out="$(curl "${CURL_OPTS[@]}" "https://raw.githubusercontent.com/OpenGithubs/Awesome-OpenRepos/main/README.md")"
    if [ -z "$out" ]; then
      out="$(curl "${CURL_OPTS[@]}" -H "Accept: application/vnd.github.raw" \
        "https://api.github.com/repos/OpenGithubs/Awesome-OpenRepos/contents/README.md")"
    fi
    if [ -z "$out" ]; then
      echo "ERROR: 未取到推荐列表，保留 README 原数量" >&2
      exit 1
    fi
    printf '%s' "$out" | grep -oE '用户推荐项目列表 *[(（][0-9]+个[)）]' | head -1
    ;;
  latest)
    out="$(curl "${CURL_OPTS[@]}" "https://raw.githubusercontent.com/OpenGithubs/Awesome-OpenRepos/main/README.md")"
    if [ -z "$out" ]; then
      out="$(curl "${CURL_OPTS[@]}" -H "Accept: application/vnd.github.raw" \
        "https://api.github.com/repos/OpenGithubs/Awesome-OpenRepos/contents/README.md")"
    fi
    if [ -z "$out" ]; then
      echo "ERROR: 未取到 Awesome-OpenRepos README" >&2
      exit 1
    fi
    printf '%s\n' "$out" | grep -E '^\| (\[#[0-9]+\]|- \|)' | head -10
    ;;
  repo)
    for r in "$@"; do
      api "repos/$r" | python3 -c '
import sys, json
d = json.load(sys.stdin)
if "stargazers_count" not in d:
    print("ERROR:", d.get("message", "unknown"))
    sys.exit(0)
print("%-45s %8s  %s  %s" % (d["full_name"], d["stargazers_count"], d["created_at"][:10], (d.get("description") or "")[:70]))
'
    done
    ;;
  pr)
    repo="${1:-}"
    shift || true
    for n in "$@"; do
      api "repos/$repo/pulls/$n" | python3 -c '
import sys, json, datetime
d = json.load(sys.stdin)
if "number" not in d:
    print("ERROR:", d.get("message", "unknown"))
    sys.exit(0)
created = datetime.datetime.strptime(d["created_at"], "%Y-%m-%dT%H:%M:%SZ") + datetime.timedelta(hours=8)
merged = d.get("merged_at")
merged = (datetime.datetime.strptime(merged, "%Y-%m-%dT%H:%M:%SZ") + datetime.timedelta(hours=8)).strftime("%Y-%m-%d %H:%M") if merged else "-"
print("#%-4s created(UTC+8)=%s  merged(UTC+8)=%s  @%s  %s" % (
    d["number"], created.strftime("%Y-%m-%d %H:%M"), merged, d["user"]["login"], d["title"][:60]))
'
    done
    ;;
  rank)
    boards="${1:-all}"
    [ "$boards" = "all" ] && boards="daily weekly monthly"
    for b in $boards; do
      echo "== $b =="
      api_raw "discoverhubgroup/product-${b}-rank" | python3 "$script_dir/parse_rank.py" "$b" "${TOP_N:-3}"
    done
    ;;
  *)
    echo "用法: bash github_info.sh rank [daily|weekly|monthly|all] | repo owner/name ... | pr owner/repo <pr_number> ..." >&2
    exit 1
    ;;
esac
