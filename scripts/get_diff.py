#!/usr/bin/env python3
"""
获取 Git 代码差异的工具脚本
用法:
    python get_diff.py              # 最近一次提交
    python get_diff.py --cached     # 暂存区
    python get_diff.py --working    # 工作区变更
    python get_diff.py <commit>     # 特定提交
    python get_diff.py <base> <head> # 两个提交之间
"""

import subprocess
import sys
import argparse
import json
from pathlib import Path
from datetime import datetime


def run_git_command(cmd: list[str], cwd: str = None) -> tuple[str, str, int]:
    """执行 git 命令并返回结果"""
    try:
        result = subprocess.run(
            ["git"] + cmd,
            capture_output=True,
            text=True,
            cwd=cwd or Path.cwd()
        )
        return result.stdout, result.stderr, result.returncode
    except Exception as e:
        return "", str(e), 1


def get_current_branch() -> str:
    """获取当前分支名"""
    stdout, _, code = run_git_command(["branch", "--show-current"])
    return stdout.strip() if code == 0 else "unknown"


def get_commit_info(commit: str = "HEAD") -> dict:
    """获取提交信息"""
    stdout, _, code = run_git_command([
        "log", "-1", "--format=%H%n%an%n%ae%n%ai%n%s", commit
    ])
    if code != 0:
        return {}
    lines = stdout.strip().split("\n")
    if len(lines) >= 5:
        return {
            "hash": lines[0],
            "author": lines[1],
            "email": lines[2],
            "date": lines[3],
            "message": lines[4]
        }
    return {}


def get_diff_stats(diff_output: str) -> dict:
    """分析 diff 统计信息"""
    lines = diff_output.split("\n")
    stats = {
        "files_changed": set(),
        "additions": 0,
        "deletions": 0,
        "file_details": {}
    }

    current_file = None
    for line in lines:
        # 检测文件变更
        if line.startswith("diff --git"):
            parts = line.split()
            if len(parts) >= 3:
                # 提取文件名 (a/path -> path)
                file_path = parts[2].lstrip("a/")
                stats["files_changed"].add(file_path)
                current_file = file_path
                stats["file_details"][current_file] = {"additions": 0, "deletions": 0}

        # 统计增删行
        if line.startswith("+") and not line.startswith("+++"):
            stats["additions"] += 1
            if current_file:
                stats["file_details"][current_file]["additions"] += 1
        elif line.startswith("-") and not line.startswith("---"):
            stats["deletions"] += 1
            if current_file:
                stats["file_details"][current_file]["deletions"] += 1

    stats["files_changed"] = list(stats["files_changed"])
    return stats


def get_diff(
    mode: str = "last_commit",
    commit: str = None,
    base: str = None,
    include_stats: bool = True
) -> dict:
    """
    获取代码差异

    Args:
        mode: 模式 - last_commit/cached/working/commit/range
        commit: 单个提交 hash
        base: 基础提交 (用于 range 模式)
        include_stats: 是否包含统计信息

    Returns:
        包含 diff 和元数据的字典
    """
    result = {
        "success": False,
        "branch": get_current_branch(),
        "mode": mode,
        "diff": "",
        "stats": None,
        "commit_info": None,
        "error": None
    }

    # 构建 git diff 命令
    if mode == "last_commit":
        cmd = ["diff", "HEAD~1", "HEAD"]
        result["commit_info"] = get_commit_info("HEAD")
    elif mode == "cached":
        cmd = ["diff", "--cached"]
    elif mode == "working":
        cmd = ["diff"]
    elif mode == "commit" and commit:
        cmd = ["diff", f"{commit}~1", commit]
        result["commit_info"] = get_commit_info(commit)
    elif mode == "range" and base and commit:
        cmd = ["diff", base, commit]
        result["commit_info"] = get_commit_info(commit)
    else:
        result["error"] = f"Invalid mode or missing parameters: {mode}"
        return result

    # 执行命令
    stdout, stderr, code = run_git_command(cmd)

    if code != 0:
        result["error"] = stderr or "Git command failed"
        return result

    result["diff"] = stdout
    result["success"] = True

    if include_stats and stdout:
        result["stats"] = get_diff_stats(stdout)

    return result


def main():
    parser = argparse.ArgumentParser(
        description="获取 Git 代码差异",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
    %(prog)s                    # 最近一次提交
    %(prog)s --cached           # 暂存区变更
    %(prog)s --working          # 工作区变更
    %(prog)s abc123             # 特定提交
    %(prog)s main HEAD          # 分支差异
    %(prog)s --json             # JSON 格式输出
        """
    )
    parser.add_argument("commit", nargs="?", help="提交 hash")
    parser.add_argument("base", nargs="?", help="基础提交/分支")
    parser.add_argument("--cached", action="store_true", help="审查暂存区")
    parser.add_argument("--working", action="store_true", help="审查工作区")
    parser.add_argument("--json", action="store_true", help="JSON 格式输出")
    parser.add_argument("--stats-only", action="store_true", help="只输出统计信息")

    args = parser.parse_args()

    # 确定模式
    if args.cached:
        mode = "cached"
    elif args.working:
        mode = "working"
    elif args.base and args.commit:
        mode = "range"
    elif args.commit:
        mode = "commit"
    else:
        mode = "last_commit"

    # 获取差异
    result = get_diff(
        mode=mode,
        commit=args.commit,
        base=args.base if args.base else None,
        include_stats=not args.stats_only
    )

    # 输出
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        if not result["success"]:
            print(f"Error: {result['error']}", file=sys.stderr)
            sys.exit(1)

        # 打印摘要
        print(f"Branch: {result['branch']}")
        print(f"Mode: {mode}")

        if result.get("commit_info"):
            info = result["commit_info"]
            print(f"Commit: {info.get('hash', '')[:8]}")
            print(f"Author: {info.get('author', '')}")
            print(f"Date: {info.get('date', '')}")
            print(f"Message: {info.get('message', '')}")

        if result.get("stats"):
            stats = result["stats"]
            print(f"\nFiles: {len(stats['files_changed'])}")
            print(f"Additions: +{stats['additions']}")
            print(f"Deletions: -{stats['deletions']}")

            if stats["file_details"]:
                print("\nFile Details:")
                for file, detail in stats["file_details"].items():
                    print(f"  {file}: +{detail['additions']} -{detail['deletions']}")

        if not args.stats_only:
            print("\n" + "="*50 + "\n")
            print(result["diff"])


if __name__ == "__main__":
    main()
