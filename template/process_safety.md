# 프로세스 종료 규칙

- 내가 띄운 프로세스는 띄울 때 PID 를 적어 두고 그 PID 만 `kill` 한다. `pkill -f` 는 PID 를 모를 때만 쓴다.
- `pkill`·`pgrep` 의 옵션은 반드시 패턴 **앞**에 쓴다: `pkill -u "$(id -u)" -f "패턴"`. macOS 는 패턴 뒤의 `-u` 를 옵션이 아니라 검색어로 읽어, 인자에 `-u` 가 든 프로세스(`--user-data-dir` 등)를 모두 죽인다. 2026-12-23 `pkill -f "next-server" -u $(id -u)` 한 줄로 VS Code·Chrome·Orca 의 자식 프로세스가 전부 종료됐다.
- `pkill` 전에 같은 인자로 `pgrep -fl` 을 먼저 돌려, 내가 띄운 것만 걸리는지 눈으로 확인한다. `next-server`·`node` 처럼 사용자의 개발 서버도 걸리는 넓은 패턴은 쓰지 않는다.
- 옵션 순서가 틀린 `pkill`·`pgrep` 은 훅(`~/.claude/hooks/pkill-guard.py`)이 실행 전에 막는다. 막히면 우회하지 말고 순서를 고쳐 다시 실행한다. `bash -c` 로 감싸거나 전체 경로(`/usr/bin/pkill`)로 쓴 명령은 훅이 못 막으므로 그렇게 쓰지 않는다.
