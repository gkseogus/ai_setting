"""PreToolUse 훅: 옵션이 패턴 뒤에 온 pkill/pgrep 을 실행 전에 막는다.

macOS 의 pkill/pgrep 은 첫 패턴에서 옵션 해석을 멈춘다. `pkill -f "x" -u 501` 의 `-u` 는
검색어가 되어, 인자에 `-u` 가 든 프로세스(`--user-data-dir` 등)를 모두 종료한다.

실수 방지용이라 `bash -c "pkill ..."`, 셸에 넘기는 heredoc, 전체 경로(`/usr/bin/pkill`)는 막지 못한다.

점검: python3 claude/pkill-guard.py --self-test
"""

from __future__ import annotations  # macOS 기본 python3 는 3.9

import getopt
import json
import os
import re
import shlex
import sys

OPTIONS = "LIafilnoqvxF:G:P:U:d:g:t:u:"  # macOS man pkill
SEPARATORS = ";&|()\n"
SIGNAL = re.compile(r"-(\d+|[A-Z]{2,}\d?|(?i:(sig)?(hup|int|quit|kill|term|stop|cont|usr[12])))")
HEREDOC = re.compile(r"<<-?\s*(['\"]?)([\w.-]+)\1[^\n]*\n.*?\n\s*\2(?=\n|$)", re.S)
QUOTED_OR_COMMENT = re.compile(r"""('[^']*'|"(?:\\.|[^"\\])*"|\\.)|(?<!\S)#[^\n]*""", re.S)
# 뒤에 오는 pkill 이 이 맥에서 실행되지 않는 명령
NOT_LOCAL = {"ssh", "echo", "grep", "rg", "man"}
REASON = (
    "macOS 의 pkill/pgrep 은 패턴 뒤의 옵션을 검색어로 읽어 관계없는 프로세스까지 종료합니다: `{found}`. "
    '옵션을 패턴 앞에 쓰세요: pkill -u "$(id -u)" -f "패턴". '
    "종료하기 전에 같은 인자로 pgrep -fl 을 돌려 대상을 확인하고, 직접 띄운 프로세스는 PID 로 kill 하세요."
)


def tokenize(text: str) -> list[str]:
    lexer = shlex.shlex(text, posix=True, punctuation_chars=SEPARATORS + "<>")
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    lexer.commenters = ""
    return list(lexer)


def split_commands(text: str) -> list[list[str]]:
    try:
        tokens = tokenize(text)
    except ValueError:  # 따옴표 짝이 안 맞으면 줄 단위로 다시 본다
        tokens = []
        for line in text.split("\n"):
            try:
                tokens += [*tokenize(line), "\n"]
            except ValueError:
                continue
    commands: list[list[str]] = [[]]
    for token in tokens:
        if token.strip(SEPARATORS):
            commands[-1].append(token)
        else:
            commands.append([])
    return commands


def find_misordered(command: str) -> str | None:
    """옵션이 패턴 뒤에 온 pkill/pgrep 호출을 돌려준다. 없으면 None."""
    text = command.replace("\\\n", " ")
    text = HEREDOC.sub("", text)  # heredoc 본문은 글이다
    text = QUOTED_OR_COMMENT.sub(lambda match: match[1] or "", text)  # 주석을 지운다
    parts: list[str] = []
    substitution = re.compile(r"\$\(([^()]*)\)|`([^`]*)`")
    while match := substitution.search(text):  # $(...) 안쪽은 따로 검사한다
        parts.append(match[1] or match[2] or "")
        text = text[: match.start()] + "SUB" + text[match.end() :]
    for words in (words for part in [*parts, text] for words in split_commands(part)):
        at = next((i for i, word in enumerate(words) if os.path.basename(word) in {"pkill", "pgrep"}), None)
        if at is None or NOT_LOCAL & set(words[:at]):
            continue
        args = words[at + 1 :]
        if args and SIGNAL.fullmatch(args[0]):  # -9, -TERM
            args = args[1:]
        try:
            patterns = getopt.getopt(args, OPTIONS)[1]
        except getopt.GetoptError:  # 없는 옵션이면 pkill 도 아무것도 끄지 않고 끝난다
            continue
        if any(pattern.startswith("-") for pattern in patterns[1:]):  # 첫 패턴은 `--` 뒤라면 - 로 시작해도 된다
            return " ".join(words)
    return None


def self_test() -> None:
    blocked = [
        'pkill -f "next-server" -u $(id -u)',  # 2026-12-23 사고 명령
        'cd /tmp && pkill -f "next-server" -u $(id -u) 2>/dev/null; echo ok',
        "kill $(pgrep -f vite -u 501)",
        "kill `pgrep -f vite -u 501`",
        "pgrep -f x -l | xargs kill",
        "# don't stop\npkill -9 -f x -u 501",
        'pkill -f "x" \\\n  -u 501',
        "pkill -f x -u 501 # don't worry",
        "pkill -f x 2>/dev/null -u 501",
        "pkill -kill -f x -u 501",
        "pkill -ABRT -f x -u 501",
        'pkill -f -- "x" -u 501',
    ]
    allowed = [
        'pkill -u "$(id -u)" -f "next-server"',
        "pkill -u $(id -u) -f x",
        'pkill -9 -f "worker.main"',
        "pkill -TERM -P $pid 2>/dev/null",
        'pkill -f "ssh.*-L 5433"',
        "pgrep -fl node | head -5",
        'ssh host "pkill -f x -u app"',
        'git commit -m "pkill -f x -u y 금지"',
        "cat > a.md <<'EOF'\npkill -f x -u y\nEOF",
        "cat > a.md <<'END-A'\npkill -f x -u y\nEND-A",
        'pkill -f -- "-L 5433"',
        "pgrep -f x # -u 는 필요 없음",
        'pgrep -f "a #b" 2>&1 | head -5',
    ]
    for command in blocked:
        assert find_misordered(command), f"막아야 함: {command}"
    for command in allowed:
        assert not find_misordered(command), f"통과해야 함: {command}"
    print(f"통과: 차단 {len(blocked)}개, 허용 {len(allowed)}개")


def main() -> None:
    if "--self-test" in sys.argv:
        return self_test()
    found = find_misordered(json.load(sys.stdin).get("tool_input", {}).get("command", ""))
    if found:
        decision = {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": REASON.format(found=found),
        }
        print(json.dumps({"hookSpecificOutput": decision}, ensure_ascii=False))


if __name__ == "__main__":
    main()
