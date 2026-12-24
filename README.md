# ai_setting

AI 코딩 에이전트별 환경 세팅 및 공유 설정을 관리하는 저장소.

## 빠른 설치

```bash
git clone https://github.com/gkseogus/ai_setting.git ~/ai_setting
cd ~/ai_setting
./setup.sh
```

새 디바이스에서 위 3줄만 실행하면 Claude Code 커스텀 세팅이 완료됩니다.

## 설치 전 주의

`setup.sh` 는 아래 파일을 **덮어씁니다**. 이미 있으면 같은 위치에 `.bak` 로 백업한 뒤 새로 씁니다.

- `~/.claude/settings.json` → `~/.claude/settings.json.bak`
- `~/.claude/settings.local.json` → `~/.claude/settings.local.json.bak`
- `~/CLAUDE.md` → `~/CLAUDE.md.bak`

기존 설정(권한, 플러그인, 글로벌 규칙)이 있으면 실행 전에 내용을 확인하고, 실행 후 `.bak` 에서 필요한 부분을 다시 옮깁니다. `.bak` 은 실행할 때마다 새로 덮어써집니다.

## 개인 설정

회사·개인 고정값(Jira 사이트, RDS 목록, 보고서 브랜드명 등)은 저장소가 아니라 `~/.claude/ai_setting.local.md` 에 둡니다. `setup.sh` 가 이 파일이 없을 때만 `template/ai_setting.local.example.md` 를 복사하고, 이미 있으면 건드리지 않습니다. 쓰는 커맨드의 절만 채우면 됩니다.

| 절 | 읽는 커맨드 | 내용 |
|----|-------------|------|
| `## brand` | `/weekly_report` | 주간 보고서 PDF 상단 라벨·푸터의 회사명 |
| `## weekly_report` | `/weekly_report` | 작성자 |
| `## aeo_report` | `/aeo_report` | 기본 Vercel `팀/프로젝트` |
| `## jira_project` | `/jira_project` | 사이트, 기본 프로젝트 키·담당자, 이슈 타입 이름, 필수 필드, 우선순위·transition id |
| `## ssh-rds-tunnel` | `/ssh-rds-tunnel` | AWS 리전, RDS 터널 목록(이름·방식·게이트웨이·로컬 포트) |
| `## zta_check` | `/zta_check` | 기본 회사 (인자로 회사를 주지 않았을 때 점검할 회사. 자사·타사를 가르는 기준) |

값을 비워 두면 커맨드가 실행 중에 묻거나 기본 동작으로 처리합니다. 예를 들어 Jira 담당자는 현재 사용자, AWS 리전은 `aws configure` 값을 쓰고, 브랜드명은 보고서에서 생략합니다. Jira 의 우선순위·transition id·필수 필드는 `기본 프로젝트 키` 프로젝트에만 쓰고, 다른 프로젝트는 조회해서 씁니다.

## 커맨드 수정

`~/.claude/commands/` 의 설치본은 `{{AI_SETTING_DIR}}` 자리표시자를 clone 경로로 치환한 **복사본**입니다. 커맨드를 고칠 때는 저장소의 `commands/*.md` 를 수정한 뒤 6단계 루프만 다시 실행해 복사합니다.

```bash
cd ~/ai_setting
for f in commands/*.md; do
  sed "s|{{AI_SETTING_DIR}}|$PWD|g" "$f" > ~/.claude/commands/"$(basename "$f")"
done
```

`./setup.sh` 전체를 다시 실행해도 되지만, 그러면 `settings.json`·`settings.local.json`·`~/CLAUDE.md` 도 다시 덮어씁니다.

## 구조

```
ai_setting/
├── setup.sh                        # 원클릭 세팅 스크립트
├── template/                       # 템플릿 파일
│   ├── frontend_conventions.md     # 프론트엔드 글로벌 컨벤션 (14항목, 문서 업데이트·테스트 코드 포함)
│   ├── backend_conventions.md      # 백엔드 글로벌 컨벤션 (11항목, 상수 분리·문서 업데이트·테스트 코드 포함)
│   ├── mobile_conventions.md       # 모바일(Flutter) 글로벌 컨벤션 (14항목, 프론트엔드 컨벤션과 같은 절 구성)
│   ├── error_handling.md           # 에러 처리 룰 (표면 vs 근본 판단, 5단계)
│   ├── process_safety.md           # 프로세스 종료 규칙 (PID 우선, pkill 옵션은 패턴 앞)
│   ├── pull_request_template.md    # PR 템플릿 원본
│   ├── ai_setting.local.example.md # 개인 설정 예시 (setup.sh 가 ~/.claude/ai_setting.local.md 로 복사)
│   ├── zta_checklist.md            # /zta_check 기준표 (KISA 제로트러스트 가이드라인 2.0 세부역량 52개의 확인 질문·볼 곳·원문 쪽 번호·NIST/CISA 대응)
│   ├── weekly_report_template.html # /weekly_report PDF 고정 디자인 (브라운/크림 톤, 브랜드명은 개인 설정)
│   ├── aeo_report_template.html    # /aeo_report PDF 고정 디자인 (브라운/크림 톤)
│   └── aeo_report_gen.py           # /aeo_report 봇 분류·AEO 지표 계산·템플릿 채우기 생성기
├── commands/                       # 커스텀 슬래시 커맨드 (에이전트 공통)
│   ├── commit.md                   # /commit 커맨드
│   ├── create_pr.md                # /create_pr 커맨드
│   ├── frontend_convention.md      # /frontend_convention 커맨드
│   ├── backend_convention.md       # /backend_convention 커맨드
│   ├── mobile_convention.md        # /mobile_convention 커맨드
│   ├── ssh-rds-tunnel.md           # /ssh-rds-tunnel 커맨드 (SSH/SSM 터널)
│   ├── notion_diary.md             # /notion_diary 커맨드
│   ├── weekly_report.md            # /weekly_report 커맨드 (노션 일지 → 주간 보고서 PDF)
│   ├── jira_project.md             # /jira_project 커맨드
│   ├── root_cause.md               # /root_cause 커맨드 (에러 근본 원인 추적 + 검증)
│   ├── aeo_report.md               # /aeo_report 커맨드 (Vercel Bot Name → AEO 지표 PDF)
│   ├── type_error_fix.md           # /type_error_fix 커맨드 (타입 진단 근본 수정 + pyright 검증)
│   ├── design_loop.md              # /design_loop 커맨드 (Figma → taste 구현 → Playwright 캡처 → Impeccable 검수)
│   ├── final_test.md               # /final_test 커맨드 (운영 스모크 + 회귀 테스트 최종 판정)
│   ├── slack_share.md              # /slack_share 커맨드 (작업·배포 슬랙 공유 글 추천)
│   ├── security_daily.md           # /security_daily 커맨드 (최신 보안 이슈 점검 → 노션 데일리 보고서)
│   └── zta_check.md                # /zta_check 커맨드 (제로트러스트 성숙도 점검 → Markdown + 노션 보고서)
├── claude/                         # Claude Code 세팅
│   ├── claude-setup.md             # 설치 및 설정 가이드 (상세)
│   ├── product-management-ko.sh    # 기획 플러그인 스킬 설명 한글화
│   ├── ponytail-ko.sh              # ponytail 플러그인 스킬 설명 한글화 (플러그인 업데이트 후 재실행)
│   ├── pkill-guard.py              # 옵션 순서가 틀린 pkill/pgrep 을 막는 PreToolUse 훅 (점검: --self-test)
│   └── settings.local.json         # 권한 설정 템플릿
├── LICENSE                         # MIT
└── README.md
```

## setup.sh가 하는 일

| 단계 | 내용 |
|------|------|
| 1 | Claude Code 설치 확인 (없으면 npm 설치) |
| 2 | `~/.claude/commands/`, `~/.claude/hud/`, `~/.claude/hooks/` 디렉토리 생성 |
| 3 | `~/.claude/settings.json` 생성 (플러그인, HUD, 환경변수, 훅) + `claude/pkill-guard.py` 를 `~/.claude/hooks/` 에 복사 |
| 4 | `~/.claude/settings.local.json` 복사 (권한 설정) |
| 5 | `~/CLAUDE.md` 생성 (프론트엔드/백엔드/모바일/에러 처리/프로세스 종료 룰 참조, 기존 파일은 `~/CLAUDE.md.bak` 로 백업) |
| 6 | `commands/*.md` 전부를 `{{AI_SETTING_DIR}}` → clone 경로로 치환해 `~/.claude/commands/` 에 등록 + `~/.claude/ai_setting.local.md` 가 없으면 예시 복사 |
| 7 | OMC, Figma, Product Management(기획), Ponytail(최소 코드 모드) 플러그인 설치 + 기획·Ponytail 스킬 설명 한글화 |
| 8 | MCP 서버 등록 (Playwright, GitHub CLI, GWS CLI, Notion, Atlassian) + Skill Creator 플러그인 |
| 9 | 디자인 스택: taste-skill(`design-taste-frontend`), Impeccable 플러그인, Framelink(Figma) MCP (`FIGMA_API_KEY` 있을 때만) |
| 10 | 보안 감사 스킬: `cloudflare/security-audit-skill` (스킬 `security-audit`) |

## MCP 서버

| MCP 서버 | 패키지/커맨드 | 용도 |
|-----------|---------------|------|
| Playwright | `npx @playwright/mcp@latest` | 브라우저 자동화, E2E 테스트 |
| GitHub CLI | `gh mcp` (via `shuymn/gh-mcp`) | GitHub 이슈/PR/리포 관리 |
| GWS CLI | `npx gws-mcp-server@latest` | Google Workspace (Drive, Sheets, Calendar, Gmail) |
| Notion | `https://mcp.notion.com/mcp` (HTTP, OAuth) | Notion 페이지/DB 조회 및 편집 |
| Atlassian | `https://mcp.atlassian.com/v1/mcp` (HTTP, OAuth) | Jira 이슈/프로젝트, Confluence 페이지 조회 및 생성 |
| Framelink (Figma) | `npx -y figma-developer-mcp --stdio` (env `FIGMA_API_KEY`) | Figma 디자인 **읽기** — REST API 기반, 무료 플랜 호출 제한 없음 |
| Figma 공식 | `figma` 플러그인 (`https://mcp.figma.com/mcp`, OAuth) | Figma **쓰기**(`use_figma`) — 무료(Starter) 플랜 **월 6회** 한도 |
| Skill Creator | `claude plugin install skill-creator` | 커스텀 스킬 생성 (플러그인) |

## 에이전트별 세팅

| 에이전트 | 디렉토리 | 상태 |
|----------|----------|------|
| Claude Code | `claude/` | 설정 완료 |

## 커스텀 슬래시 커맨드

| 명령어 | 설명 |
|--------|------|
| `/commit` | 변경점 분석 후 `[타입] 한글 설명` 형식으로 **파일 단위 커밋** (파일마다 개별 커밋, 모노레포 자동 감지) |
| `/create_pr` | 커밋 분석 후 PR 템플릿 기반 GitHub PR 자동 생성 |
| `/frontend_convention` | 프론트엔드 컨벤션 기준으로 코드 검토 및 자동 수정 (상수/타입/훅/API 규칙 + 문서·테스트 동반 갱신 검사) |
| `/backend_convention` | 백엔드 컨벤션 기준으로 코드 검토 및 자동 수정 (레이어 분리, 상수 분리, 리턴 타입, 네이밍, 린트 + 문서·테스트 동반 갱신 검사) |
| `/mobile_convention` | 모바일(Flutter) 컨벤션 기준으로 코드 검토 및 자동 수정 (폴더 구조, 상수/네이밍/위젯 분리/상태/API 규칙, `flutter analyze`·`flutter test` + 문서·테스트 동반 갱신 검사) |
| `/ssh-rds-tunnel` | RDS 터널 연결 — SSM 포트포워딩 또는 베스천 SSH 방식 자동 분기 (등록 목록은 개인 설정 파일, 목록에서 선택 또는 직접 입력) |
| `/notion_diary` | 현재 세션에서 한 작업을 노션 일지(`일지 > YYYY-MM > YYYY-MM-DD`)에 음슴체로 비개발자도 볼 수 있게 자동 정리 |
| `/weekly_report` | 이번 주(월~일) 노션 일지를 모아 대표 보고용 주간 업무 보고서(진행/완료·결론/지연·확인 필요/다음 주 예정/대표 결정 사항)를 평어·개조식으로 재구성해 PDF(기본 `~/Desktop`, 인자로 경로 지정)로 저장 |
| `/jira_project` | 새 기능/이니셔티브 단위로 Jira 에 Epic 1개 + 하위 Story/Task 트리를 한 번에 등록 (사이트·기본 프로젝트·필수 필드는 개인 설정) |
| `/root_cause` | 에러/버그 발생 시 "뿌리 뽑기 vs 싹 자르기" Triage → 근본 원인 추적(5 Whys + 유사 패턴) → 수정 → 검증(증상 재현 불가/유사/회귀/테스트) → 5항목 보고 |
| `/aeo_report` | Vercel Observability Edge Requests(Bot Name) → AEO 지표 리포트 PDF. AI 답변엔진(OpenAI/Anthropic/Google/Perplexity 등) 크롤러 유입·점유율·캐시율을 벤더별 집계 + 전체 봇 분류(AI/Search/SEO/Social/Other). 기본 `~/Desktop`, 인자로 프로젝트/기간/경로 지정 |
| `/type_error_fix` | Pylance/pyright 타입 진단을 `# type: ignore` 없이 근본 수정 — Triage(런타임 버그 vs 타입 계약 누락) → Unknown 발원지 추적 → 패턴 카탈로그(Protocol 바운드, Optional 좁히기, overload 등) 적용 → pyright CLI 0 errors + pytest 런타임 불변 검증 → 5항목 보고 |
| `/design_loop` | Figma URL(또는 설명) → Framelink 로 읽기 → `design-taste-frontend` 규칙 + 프론트 컨벤션으로 구현 → Playwright 375/1440 캡처 → `/impeccable audit`·`polish` → visual-verdict 로 원본 비교(최대 3회). 공식 Figma MCP 는 명시 요청 + 동의 시에만 사용 |
| `/final_test` | 운영 최종 검증 — 변경 범위(`--since` 기준 git diff) 분석 → 스모크/회귀/화면 비교 체크리스트 승인 → 운영 **읽기 전용** 스모크(헬스체크·핵심 API·Playwright 375/1440 콘솔·네트워크 에러) → 회귀(pytest/vitest/CI 결과 + 읽기 전용 E2E + 변경 기능 수동 흐름) → 화면이 바뀐 곳은 변경 전·후를 나란히 합치고 변경 후에 바뀐 요소를 자홍색 테두리로 표시한 PNG 한 장씩 `~/Desktop/final_test_<프로젝트>_<일시>/` 에 저장(모바일 앱 화면은 Android 에뮬레이터·iOS 시뮬레이터에서 변경 전·후 빌드를 로컬 서버·시험 계정에 붙여 찍음) → PASS/FAIL/SKIP 표 + P0~P2 판정(롤백/핫픽스 권고). 쓰기 요청은 항목별 동의 필수, 수정은 `/root_cause` 로 위임 |
| `/slack_share` | 작업·배포 내용을 슬랙 공유 글로 추천 — 유형(`배포` 프로젝트 채널 확인 요청 / `공지` 전사 `@channel` / `결과` 검증·논의 스레드 / `보안` 보안 점검 결과를 `#보안-점검` 에 전용 양식(영향 판정·조치·확인·남은 것)으로 / `공유` 자료·정보를 확인 요청 없이 짧게)별 양식(유형 목록은 커맨드 입력 시 회색 힌트로 표시). 제목에 `[의사결정 요청]`·`[검토 요청]`·`[현황 공유]` 를 구분해 붙이고(`공지` 는 `[공지]`), 결정·검토할 것을 제안·근거와 함께 맨 위에, 세부 데이터·기술 설명은 맨 아래 `참고사항` 에 둠. 첫 문장 존댓말 + 불릿 음슴체. 출력은 슬랙에 그대로 붙여 넣는 마크다운 원문(`-` 3단 리스트, `@이름` 멘션) + 확인 필요 목록, 슬랙 직접 전송은 명시 요청 시만 |
| `/security_daily` | 최신 보안 이슈 데일리 점검 — 대상별 직전 기록 이후 나온 이슈를 검색해 대상 프로젝트의 레포·운영 실측(의존성·이미지·서버·DB·관리형 호스팅·CI 중 있는 것)과 대조 → `영향 있음`/`영향 가능`/`낮음`/`해당 없음`/`확인 못 함` 판정 → 노션 `보안 문서` 아래 `보안 데일리 점검 보고서 (YYYY-MM-DD)` 페이지에 음슴체로 기록. 점검은 읽기 전용, 조치(패치·재부팅)는 항목별 승인 후에만 진행하고 `/final_test`·`/jira_project` 와 연계. 특정 프로젝트 전용이 아니며 인자로 대상(레포 경로·레포 모음 디렉터리·서비스 이름, 비우면 현재 레포)·기간·계기 지정 |
| `/zta_check` | 제로트러스트(ZTA) 성숙도 점검 — KISA 「제로트러스트 가이드라인 2.0」의 세부역량 52개(핵심요소 6개 + 교차기능 2개)를 `기존`/`초기`/`향상`/`최적화`/`해당 없음`/`확인 못 함` 으로 판정하고 개선 로드맵을 만들어, `~/Desktop/zta_check_<회사>_<날짜>/보고서.md` 와 노션 `<회사> > 보안 문서` 아래 `<대상> ZTA 점검 보고서 (YYYY-MM-DD)` 에 음슴체로 기록. 특정 회사 전용이 아니며 인자로 회사·대상(레포 경로·레포 모음 디렉터리·서비스 이름, 비우면 문서·질문지만)·`목표: <단계>`·`파일만`·`경로:` 지정. 증거는 실측(레포·인프라 코드·CI·클라우드 읽기 전용 조회)·문서·진술로 나눠 적고, 실측으로 못 채운 항목은 `질문지.md` 로 뽑아 `답변: <경로>` 로 받으면 같은 보고서를 갱신. 점검은 읽기 전용이고 능동 점검(포트 스캔·침투 시험)과 설정 변경은 하지 않음. CLI 조회 전에 로그인 계정이 그 회사 것인지 확인받고, 타사는 점검 동의 범위(승인자·조회 허용 범위·노션 보관 여부)를 먼저 받음. 기준표는 `template/zta_checklist.md`, 단계별 기준은 실행할 때 KISA 원문 PDF(`~/.claude/zta_check/`, 없으면 내려받음)에서 읽음 |

## 기획 플러그인

Anthropic 공식 `product-management` 플러그인 (`anthropics/knowledge-work-plugins`). 7단계에서 설치된다.

```bash
claude plugin marketplace add anthropics/knowledge-work-plugins
claude plugin install product-management@knowledge-work-plugins
```

| 스킬 | 용도 |
|------|------|
| `/product-management:write-spec` | 기획서·PRD 작성 |
| `/product-management:roadmap-update` | 로드맵 갱신 |
| `/product-management:sprint-planning` | 스프린트 계획 |
| `/product-management:stakeholder-update` | 이해관계자 보고 글 |
| `/product-management:synthesize-research` | 사용자 리서치 종합 |
| `/product-management:competitive-brief` | 경쟁사 분석 |
| `/product-management:metrics-review` | 지표 리뷰 |
| `/product-management:product-brainstorming`, `/product-management:brainstorm` | 아이디어 발산 |

스킬 설명(`description`)은 원래 영어라서 7단계에서 `claude/product-management-ko.sh` 가 한글로 바꾼다. 플러그인이 새 버전으로 올라가면 영어로 돌아가므로 그때 다시 실행한다 (새 세션부터 적용).

```bash
./claude/product-management-ko.sh
```

플러그인이 MCP 서버 16개(Slack, Linear, Asana, Notion, Atlassian, Figma, Amplitude 등)를 함께 등록한다. 쓰는 것만 `/mcp` 에서 인증하고 나머지는 그대로 둔다.

## 디자인 스택

| 도구 | 역할 | 설치 |
|------|------|------|
| taste-skill | 레이아웃·타이포·모션·간격 "취향" 규칙 (스킬 `design-taste-frontend`) | `npx -y skills add leonxlnx/taste-skill --skill design-taste-frontend --agent claude-code -g -y` |
| Impeccable | 디자인 검수 커맨드 (`/impeccable audit`, `/impeccable polish`, `/impeccable critique` 등) | `claude plugin marketplace add pbakaus/impeccable` → `claude plugin install impeccable@impeccable` |
| Framelink | Figma 읽기 (무제한) | 아래 PAT 설정 후 `./setup.sh` 재실행 |
| Figma 공식 MCP | Figma 쓰기 (월 6회) | `/mcp` → `plugin:figma` OAuth |
| Playwright MCP | 스크린샷·콘솔 확인 | 8단계에서 등록됨 |

**규칙 우선순위**: 프로젝트 컨벤션(`template/frontend_conventions.md`) > taste-skill > Impeccable.

### 최초 설정
1. Figma → Settings → Security → Personal access tokens 에서 토큰 발급 (File content: Read)
2. `export FIGMA_API_KEY=<토큰>` 후 `./setup.sh` 재실행 (토큰은 저장소에 커밋하지 않는다), 또는 단독 등록:
   ```bash
   claude mcp add framelink -s user -e FIGMA_API_KEY=$FIGMA_API_KEY -- npx -y figma-developer-mcp --stdio --no-telemetry
   ```
3. 프론트 프로젝트 루트에서 `/impeccable init` 1회 실행

### 사용 예시
```
/design_loop https://www.figma.com/design/AbC123/App?node-id=12-34 http://localhost:5173
```

### /final_test 사용 예시
```
/final_test https://app.example.com https://api.example.com --since v1.4.0
```

### /slack_share 사용 예시
```
/slack_share 배포 오늘 커밋
/slack_share 공지 상품게시 기능 출시
/slack_share 보안 오늘 점검 보고서
/slack_share 공유 쿠팡 API 정리 문서
```

### /security_daily 사용 예시
```
/security_daily
/security_daily ~/projects 최근 3일
```

### /zta_check 사용 예시
```
/zta_check
/zta_check 예시상사 ~/work/order 목표: 향상
/zta_check 예시상사 파일만
/zta_check 답변: ~/Desktop/zta_check_예시상사_2026-12-10/질문지.md
```
쓸 수 있는 옵션은 커맨드 입력 시 회색 힌트로 표시된다. 회사 이름만 주면 실측 없이 문서와 질문지로 점검한다. 담당자가 채운 질문지를 `답변:` 으로 주면 새 보고서를 만들지 않고 원래 보고서를 갱신한다.

## 보안 감사 스킬

Cloudflare 공식 `security-audit` 스킬 ([cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill)). 10단계에서 `~/.claude/skills/security-audit` 에 설치된다.

```bash
npx -y skills add cloudflare/security-audit-skill --skill security-audit --agent claude-code -g -y
```

- 보안 질문·특정 코드 리뷰는 **가이드 모드**로 동작한다. 산출물 파일을 만들지 않는다.
- "이 코드베이스 보안 감사해줘"처럼 전체 감사·모의해킹·리포트를 명시적으로 요청하면 **전체 감사 모드**(정찰 → 커버리지 기반 헌팅 → 반증 검증 → `findings.json` → 독립 재검증 → 리포트 6단계)로 동작한다. 서브에이전트를 여러 개 띄우므로 비용이 크다.
- 전체 감사 산출물은 기본 `~/security-audit-skill/<레포명>/run-<N>/` 에 저장된다. 레포 안에는 사용자가 경로를 직접 지정하고 그 디렉터리 전체가 git 에서 무시될 때만 쓴다. 아니면 외부 경로를 다시 묻는다.
- 대상 코드 실행(빌드·테스트·퍼저 등)은 OS 수준 샌드박스가 외부 네트워크 차단·허용 목록 환경변수·scratch 경로에만 쓰기·CPU/메모리/시간 제한을 모두 갖출 때만 한다. 하나라도 없으면 실행하지 않고 해당 후보를 `needs_validation` 으로 남긴다.
- `/security_daily` 는 새로 공개된 CVE·보안 이슈가 내 의존성·운영 환경에 해당하는지 대조하는 커맨드이고, `security-audit` 는 내 코드 자체의 취약점을 찾는 스킬이다. `/zta_check` 는 취약점이 아니라 구조(인증·망 분리·권한·로그 등)가 제로트러스트 원칙에 얼마나 가까운지를 성숙도 단계로 매기는 커맨드다.

```
이 레포 보안 감사해줘
./src 의 인증 흐름에서 취약점 찾아줘
보안 감사 결과를 ~/audits/my-project 에 저장해줘
```

## License

[MIT](LICENSE)
