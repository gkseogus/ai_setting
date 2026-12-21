배포된 **운영 환경**을 대상으로 스모크 테스트 + 회귀 테스트를 돌려 "배포해도/배포돼도 괜찮은가"를 증거 기반으로 판정하는 최종 검증 워크플로우.

인자: `$ARGUMENTS` → `<운영 URL> [API base URL] [--since <git ref>]`
- 예: `/final_test https://app.example.com https://api.example.com --since v1.4.0`
- `--since` 생략 시 가장 최근 태그, 태그가 없으면 `origin/main~10` 기준으로 변경 범위를 잡는다.
- 운영 URL 이 없으면 추측하지 말고 AskUserQuestion 으로 받는다.

## 글로벌 룰 (반드시 먼저 읽기)
@{{AI_SETTING_DIR}}/template/error_handling.md

---

## 운영 안전 규칙 (모든 단계에 우선)

- **기본은 읽기 전용**: 운영에는 `GET` / `HEAD` 요청, 페이지 조회, 클릭으로 인한 화면 이동만 허용한다.
- `POST` / `PUT` / `PATCH` / `DELETE`, 폼 제출, 결제, 메일·알림 발송, 데이터 생성은 **항목별로 사용자 동의**를 받은 뒤에만 실행한다. 동의 시에도 테스트 계정 / 테스트 데이터로만 수행하고 끝나면 정리 여부를 보고한다.
- **브라우저 점검은 쓰기 차단을 먼저 건다**: Playwright 로 운영 페이지를 열기 전에 저장 요청을 막고, 막힌 것을 확인한 뒤 연다.
  - **주소와 관계없이 전부 막는다.** 화면과 API 의 호스트가 다를 수 있으니 특정 도메인만 막지 말고 `**/*` 에 걸어 `GET` / `HEAD` / `OPTIONS` 외의 요청을 중단한다.
  - **화면만 열어도 나가는 저장 요청도 대상이다.** 글 상세의 조회수 증가, 방문 통계 전송이 대표적이다.
  - **방문 통계는 메서드와 관계없이 막는다.** 수집 요청은 `GET` 으로도 나가므로, 프로젝트가 쓰는 통계 도구의 수집 도메인을 코드·CSP 에서 찾아 함께 중단한다.
  - 사용자 동의를 받은 쓰기 항목은 그 요청만 예외로 연다. 서비스워커가 있는 사이트는 차단이 못 보는 요청이 있을 수 있으니 점검 뒤 `browser_network_requests` 로 쓰기 요청이 나가지 않았는지 다시 확인한다.
  ```js
  // browser_run_code 계열 도구로 첫 페이지 이동 전에 실행
  await page.context().route("**/*", (route) =>
    ["GET", "HEAD", "OPTIONS"].includes(route.request().method()) ? route.continue() : route.abort(),
  );
  ```
- 부하·반복 호출 금지: 같은 엔드포인트는 최대 3회, 요청 간 간격을 둔다. 부하 테스트는 이 커맨드 범위가 아니다.
- 실제 사용자 계정·개인정보 사용 금지. 로그인이 필요하면 사용자에게 테스트 계정을 요청한다.
- 토큰·쿠키·키는 출력/로그에 남기지 않는다 (마스킹).
- 이 커맨드는 **판정만** 한다. 실패를 발견해도 운영 코드를 즉석 수정·재배포하지 않는다.

---

## 실행 순서

### 1. 범위 파악 + 체크리스트 승인 (사용자 동의 게이트)
1. 프로젝트 유형 확인: 프론트(Next.js/Vite) / 백엔드(FastAPI) / 풀스택.
2. 변경 범위: `git log --oneline <since>..HEAD`, `git diff --stat <since>..HEAD` 로 이번 배포에 들어간 기능·파일을 뽑는다.
3. 엔드포인트·페이지 목록 수집: 라우터(`app/routers/*_route.py`), `src/app/**/page.tsx` 또는 라우트 정의, README. API 명세(`/openapi.json`)는 운영에서 열려 있으면 함께 참고하고, 닫혀 있으면(404) 라우터 코드로 대신한다.
4. 아래 세 목록을 표로 보여주고 AskUserQuestion 으로 승인받는다 (항목 추가/제외 가능).
   - **스모크 대상**: 헬스체크 + 핵심 페이지/API (서비스가 "살아 있는지")
   - **회귀 대상**: 이번 변경이 건드린 기능 + 그 기능과 코드를 공유하는 기존 기능 (grep 으로 호출처 확인)
   - **화면 비교 대상**: 변경 범위에 화면을 바꾸는 파일(페이지·컴포넌트·스타일·문구)이 있으면 바뀌는 화면마다 한 줄씩 적고, `변경 전` / `변경 후` 를 각각 어디서 볼지(4단계 기준)를 함께 적는다. 웹 화면만이 아니라 앱 화면(Flutter `lib/**`·`mobile/lib/**`, React Native 화면 등의 화면·위젯·문구)도 대상이고, 앱 화면은 폭 대신 기기(`android` / `ios`)를 적는다. 없으면 `화면 변경 없음`.
   - 쓰기 동작이 필요한 항목은 `⚠️ 쓰기` 표시 후 별도 동의.

### 2. 스모크 테스트 (운영, 읽기 전용)
- **API** (`curl -sS -o /dev/null -w "%{http_code} %{time_total}\n"`):
  - 헬스체크(`/health`, `/healthz` 등) 200
  - 핵심 조회 API: 상태 코드 + 응답 스키마 핵심 필드 존재 여부(`jq`) + 응답 시간
  - 인증 필요 API 에 토큰 없이 요청 시 401/403 이 나오는지 (권한 우회 없음 확인)
- **화면** (Playwright MCP):
  - 핵심 페이지를 375px / 1440px 로 열어 `browser_snapshot` 으로 내용 확인
  - `browser_console_messages` 로 console error 0건 확인
  - `browser_network_requests` 로 4xx/5xx·실패 요청 0건 확인 (서드파티 광고/분석 실패와 쓰기 차단으로 중단된 요청은 분리 표기)
  - 같은 목록으로 동의 없이 서버까지 나간 쓰기 요청 0건 확인
  - 빈 화면·에러 바운더리·"undefined"/"NaN" 텍스트 노출 여부
- **기본 인프라**: HTTPS 인증서 만료일, 주요 리다이렉트(http→https, www), `robots.txt` / `sitemap.xml` (있는 경우).

### 3. 회귀 테스트
1. **자동화 스위트 (로컬/CI)** — 배포 커밋과 같은 커밋에서 실행:
   - 백엔드: `pytest -q`
   - 프론트: `npx vitest run`
   - 결과가 이미 CI 에 있으면 `gh run list --commit <sha>` / `gh run view` 로 확인하고 재실행은 생략해도 된다.
2. **E2E 를 운영에 붙이는 경우**: `tests/e2e/**`(또는 `e2e/*.spec.ts`) 중 읽기 전용 spec 만 골라 `BASE_URL=<운영 URL> npx playwright test <spec>`. 쓰기가 섞인 spec 은 실행하지 않고 목록만 보고.
3. **변경 기능 수동 회귀 (운영, Playwright)**: 1단계 회귀 대상 각각에 대해 사용자 관점 흐름(진입 → 조회 → 필터/페이지네이션 → 상세)을 따라가며 기대 결과를 확인한다. 이전 동작과 비교가 필요하면 `git show <since>:<파일>` 로 이전 로직을 근거로 기대값을 정한다.

### 4. 화면 변경 전·후 스크린샷 (화면이 바뀐 경우만)
1단계의 화면 비교 대상이 `화면 변경 없음` 이면 이 단계를 건너뛴다.

- **어디서 찍나**: `변경 후` 는 이번 변경(HEAD)이 반영된 화면, `변경 전` 은 이번 변경 직전에 운영에 떠 있던 화면이다.
  - 배포 전: 운영 URL 이 `변경 전`, 프리뷰·스테이징 URL 이 `변경 후`.
  - 배포 후: 운영 URL 이 `변경 후`. `변경 전` 은 직전 배포 URL(Vercel 처럼 배포마다 남는 고정 URL) → 없으면 직전 배포 커밋(모르면 `<since>`)을 `git worktree add <저장소 밖 임시 경로> <커밋>` 으로 띄운 로컬 순으로 찾는다. 로컬에는 운영 자격증명이 든 `.env` 를 복사하지 않고, 끝나면 서버를 끄고 `git worktree remove` 로 지운다.
  - `변경 전` 화면의 커밋이 `<since>` 와 다르면 그 커밋을 보고에 적고, 예상 변경을 `<그 커밋>..HEAD` 기준으로 다시 잡는다. 커밋을 확인하지 못하면 `확인 못 함` 으로 적는다.
  - `변경 전` 을 볼 방법이 없으면 그 화면은 `SKIP(변경 전 화면 없음)` 으로 기록하고, 합치지 않고 `변경 후` 한 장만 `.playwright-mcp/final_test/pair/<번호>_<화면>_<폭>_after_only.png` 로 찍는다. 다른 화면으로 대신 채우지 않는다.
  - 운영이 아닌 쪽(직전 배포·프리뷰·로컬)이 빈 화면·에러로 뜨면 console·network 를 보고, 도메인·데이터가 운영과 달라 생긴 것이면 `SKIP(환경 불일치)` 로 적고 그 화면은 합치지 않는다.
- **짝 맞추기**: 한 묶음의 두 장은 같은 경로, 같은 폭(375 / 1440), 같은 상태(로그인 여부, 열린 탭·모달, 스크롤 위치)에서 `fullPage: true`, `scale: "css"` 로 찍는다. 바뀐 곳이 모달·드롭다운처럼 조작 뒤에만 보이면 양쪽에서 같은 조작을 한 뒤 찍는다.
- **안전**: 이 단계에서 여는 모든 URL(운영·프리뷰·스테이징·직전 배포·로컬)은 쓰기 차단을 건 상태로 연다. 프리뷰와 직전 배포도 운영 데이터에 붙어 있을 수 있다. 브라우저를 다시 띄웠으면 차단을 다시 걸고 확인한다. 실제 사용자 개인정보가 보이는 화면은 찍지 않고 `SKIP` 사유로 남긴다.
- **앱 화면** (모바일 앱이 있는 저장소): 브라우저로 열 수 없다는 이유로 건너뛰지 않는다. 에뮬레이터·시뮬레이터에서 찍는다.
  - 기기: `~/Library/Android/sdk/emulator/emulator -list-avds` 로 Android 에뮬레이터를, `xcrun simctl list devices` 로 iOS 시뮬레이터를 찾는다. 둘 다 없을 때만 `SKIP(앱 실행 환경 없음)` 이고, 한쪽만 있으면 그쪽만 찍고 다른 쪽에 SKIP 사유를 남긴다.
  - 빌드: `변경 후` 는 HEAD, `변경 전` 은 지금 사용자 손에 있는 앱 버전의 커밋(출시 태그·버전을 올린 커밋, 모르면 `<since>`)이다. `변경 전` 은 `git worktree add <저장소 밖 임시 경로> <커밋>` 으로 꺼내 빌드하고, 끝나면 `git worktree remove` 로 지운다.
  - 서버: 두 빌드 모두 로컬·스테이징 서버와 시험 계정에 붙인다. 앱은 화면만 열어도 푸시 토큰 등록·자동 기록 같은 쓰기를 보낼 수 있으므로 운영 서버나 실제 사용자 계정으로 로그인시키지 않는다. 저장소 README·메모리에 적힌 로컬 실행 방법을 따르고, 운영 자격증명이 든 설정 파일은 쓰지 않는다. 시험 데이터는 한 번 만들어 두 빌드가 같이 본다.
  - 짝 맞추기: 같은 기기·글자 크기·언어, 같은 계정·역할·데이터, 같은 탭·시트·스크롤 위치에서 찍는다. 바뀐 곳이 화면 아래에 있으면 양쪽에서 같은 거리만큼 스크롤(`adb shell input swipe`)해 한 묶음을 더 찍는다. 새로 생긴 화면은 `_after_only` 로 찍는다.
  - 찍기: Android 는 `adb -s <기기> exec-out screencap -p > .playwright-mcp/final_test/<번호>_<화면>_android_before.png`, iOS 는 `xcrun simctl io <기기> screenshot .playwright-mcp/final_test/<번호>_<화면>_ios_before.png`. 파일 이름의 `<폭>` 자리에 `android` / `ios` 를 쓴다.
  - 바뀐 곳 표시: 아래 웹용 코드는 앱에 쓸 수 없다. Android 는 `adb -s <기기> exec-out uiautomator dump /dev/tty` 에서 바뀐 요소(text·content-desc 로 찾는다)의 `bounds="[x1,y1][x2,y2]"` 를 읽어, 합칠 때 주소에 `&mark=x1,y1,x2,y2` 로 넘긴다(여러 개는 `;` 로 잇는다). 좌표는 스크린샷과 같은 기기 픽셀이다. 좌표를 얻지 못하면(iOS, 접근성 정보가 없는 화면) `&nomark` 로 합치고 근거 칸에 `표시 못 함(앱 좌표 없음)` 을 적는다.
- **바뀐 곳 표시** (웹 화면): `변경 후`(`_after_only` 포함)를 찍기 직전에 아래 코드로 이번 변경으로 바뀐 요소 둘레에 자홍색 테두리 상자를 얹는다. `변경 전` 에는 걸지 않는다. 화면 위에 상자를 그릴 뿐 서버로 가는 요청은 없다.
  - `SELECTORS` 는 1단계 diff 에서 바뀐 요소를 가리키는 CSS 선택자다. class 로 잡기 어려우면 `a[href="/posts"]`, `[aria-label="…"]`, `main > section:nth-of-type(2)` 같은 속성·구조 선택자를 쓴다.
  - 바뀐 요소만, 화면에 보이는 것만 잡히게 좁힌다. 상자는 요소가 놓인 자리에 그리므로 접힌 아코디언 안, 캐러셀의 가려진 칸, 닫힌 메뉴 안의 같은 링크처럼 눈에 안 보이는 요소가 함께 잡히면 빈 자리에 상자가 생긴다. 지워진 요소는 그것이 있던 자리를 감싸는 가장 가까운 부모를, 화면 전체가 바뀌었으면 `body` 를 잡는다.
  - 반환값은 `<선택자>: N개` 목록이고, N 은 그린 상자 수다. `display:none` 처럼 크기가 없거나 페이지 밖에 있는 요소는 그리지 않고 세지도 않는다. N 이 화면에서 바뀐 요소 수와 다르면 선택자를 고쳐 다시 실행한다. 다시 실행하면 앞서 그린 상자는 지워진다. 목록 대신 에러가 났으면 일부만 그려졌을 수 있으니 고쳐서 다시 실행한다.
  - `0개` 가 맞는 경우도 있다. 그 폭에서는 원래 안 보이는 요소(데스크톱 전용 사이드바 등)면 그 선택자를 뺀다. 선택자가 하나도 남지 않으면 표시 없이 찍고, 보고의 그 화면 근거 칸에 `이 폭에서는 바뀐 곳 안 보임` 으로 적는다.
  - 상자는 그린 순간의 위치에 고정된다. 폭 변경, 스크롤, 모달·탭 조작을 모두 끝낸 뒤 마지막에 실행하고, 그 뒤에 무엇이든 바꿨으면 다시 실행한다.
  ```js
  // browser_evaluate 로 실행. SELECTORS 를 바뀐 요소의 CSS 선택자로 바꾼다.
  () => {
    const SELECTORS = ["<선택자>"];
    document.querySelectorAll("[data-final-test-mark]").forEach((m) => m.remove());
    // 페이지 크기는 예전 상자를 지운 뒤에 잰다. 폭을 줄였을 때 남은 상자가 페이지를 넓혀 놓기 때문이다
    const { scrollWidth: W, scrollHeight: H } = document.scrollingElement;
    return SELECTORS.map((s) => {
      let n = 0;
      for (const el of document.querySelectorAll(s)) {
        const r = el.getBoundingClientRect();
        // 요소에서 페이지 안에 든 부분. 1px 에 못 미치면(크기 없음, 페이지 밖) 그리지 않는다
        const x1 = Math.max(0, r.left + scrollX);
        const y1 = Math.max(0, r.top + scrollY);
        const x2 = Math.min(W, r.right + scrollX);
        const y2 = Math.min(H, r.bottom + scrollY);
        if (x2 - x1 < 1 || y2 - y1 < 1) continue;
        // 요소 바깥 8px 에 그리되 페이지 밖으로 나가지 않게 자른다
        const left = Math.max(0, x1 - 8);
        const top = Math.max(0, y1 - 8);
        const m = document.createElement("div");
        m.dataset.finalTestMark = "";
        m.style.cssText = `position:absolute;left:${left}px;top:${top}px;width:${Math.min(W, x2 + 8) - left}px;height:${Math.min(H, y2 + 8) - top}px;box-sizing:border-box;border:4px solid #f0f;z-index:2147483647;pointer-events:none`;
        document.documentElement.append(m);
        n++;
      }
      return `${s}: ${n}개`;
    });
  }
  ```
- **찍기**: Playwright MCP 는 작업 폴더 밖에 저장하지 못한다. `browser_take_screenshot` 의 `filename` 을 `.playwright-mcp/final_test/<번호>_<화면>_<폭>_before.png` / `..._after.png` 로 주어 원본 두 장을 찍는다 (예: `01_posts_1440_before.png`). `<화면>` 은 영문 소문자·숫자·`-` 만 쓴다. 한글이나 공백이 들어가면 합칠 때 파일을 찾지 못한다.
- **한 장으로 합치기**: 묶음 하나는 왼쪽 `변경 전`, 오른쪽 `변경 후` 가 나란히 든 PNG 한 장이다. `변경 후` 제목 옆에는 테두리 범례(`바뀐 곳`)가 붙는다. 상자를 하나도 그리지 않은 묶음은 주소 끝에 `&nomark` 를 붙여 범례를 뺀다. 아래 경로를 한 번 걸어 두고, 묶음마다 `browser_navigate` 로 `http://final-test.invalid/?n=<번호>_<화면>_<폭>` 을 연 뒤 `browser_take_screenshot`(`fullPage: true`, `scale: "css"`)으로 `.playwright-mcp/final_test/pair/<번호>_<화면>_<폭>.png` 에 찍는다. 브라우저나 탭을 새로 열었으면 다시 건다.
  ```js
  // browser_run_code 계열 도구로 실행. DIR 의 <작업 폴더> 는 Claude Code 를 연 작업 폴더의 절대 경로로 바꾼다.
  // final-test.invalid 는 실재하지 않는 주소다. 요청을 가로채 로컬 파일로 답하므로 밖으로 나가지 않는다.
  async (page) => {
    const DIR = "<작업 폴더>/.playwright-mcp/final_test";
    await page.route((url) => url.hostname === "final-test.invalid", (route) => {
      const { pathname, searchParams } = new URL(route.request().url());
      if (pathname !== "/") return route.fulfill({ path: DIR + pathname }).catch(() => route.fulfill({ status: 404 }));
      const n = searchParams.get("n");
      if (!/^[\w-]+$/.test(n ?? "")) return route.fulfill({ status: 400, contentType: "text/plain; charset=utf-8", body: "n 은 영문·숫자·_·- 만 쓴다" });
      // 앱 화면용: mark=x1,y1,x2,y2;... 는 스크린샷 픽셀 좌표. 웹 화면은 찍기 전에 상자를 그렸으므로 넘기지 않는다
      const mark = searchParams.get("mark") ?? "";
      if (mark && !/^\d+,\d+,\d+,\d+(;\d+,\d+,\d+,\d+)*$/.test(mark)) return route.fulfill({ status: 400, contentType: "text/plain; charset=utf-8", body: "mark 는 x1,y1,x2,y2 를 ; 로 잇는다" });
      const boxes = mark.split(";").filter(Boolean).map((b) => {
        const [x1, y1, x2, y2] = b.split(",").map(Number);
        return `<i style="left:${x1 - 8}px;top:${y1 - 8}px;width:${x2 - x1 + 16}px;height:${y2 - y1 + 16}px"></i>`;
      }).join("");
      return route.fulfill({
        contentType: "text/html; charset=utf-8",
        body: `<style>body{display:flex;gap:24px;width:max-content;margin:0;padding:24px;background:#fff;font:700 28px sans-serif;align-items:flex-start}figure{margin:0}figcaption{margin-bottom:12px}img{display:block;border:1px solid #999}small{margin-left:12px;padding:2px 10px;border:4px solid #f0f;font-size:18px;vertical-align:middle}figure>div{position:relative}i{position:absolute;box-sizing:border-box;border:4px solid #f0f}</style>
  <figure><figcaption>변경 전</figcaption><img src="/${n}_before.png" alt="${n}_before.png 없음"></figure>
  <figure><figcaption>변경 후${searchParams.has("nomark") ? "" : "<small>바뀐 곳</small>"}</figcaption><div><img src="/${n}_after.png" alt="${n}_after.png 없음">${boxes}</div></figure>`,
      });
    });
  }
  ```
- **확인**: 합친 PNG 를 Read 로 열어 두 화면이 모두 들어갔는지 보고(원본이 없으면 그 자리에 `… 없음` 글자만 찍힌다. `_after_only` 는 한 화면만 든 것이 정상), 차이가 1단계에서 예상한 변경과 맞는지 비교한다. 예상에 없던 차이(깨진 레이아웃, 사라진 요소)는 `FAIL` 로 5단계에 넘긴다. 자홍색 테두리가 바뀐 곳을 둘러싸고 있는지도 본다. 어긋났거나 빈 자리에 찍혔으면 선택자를 고쳐 그 묶음을 다시 찍는다. 고쳐도 안 되면 `SELECTORS` 를 `[]` 로 실행해 상자를 지우고 `변경 후` 를 다시 찍어 `&nomark` 로 합친 뒤, 보고의 그 화면 근거 칸에 `표시 못 함(사유)` 을 적는다. 바뀐 곳이 `<dialog>`·popover 처럼 브라우저 최상위 레이어에 뜬 모달 안이면 상자가 그 밑에 깔려 보이지 않는다. 선택자로는 해결되지 않으니 다시 시도하지 말고, 바로 위 절차(상자 지우기 → `변경 후` 다시 찍기 → `&nomark` 로 합치기)를 밟아 `표시 못 함(최상위 레이어)` 로 적는다.
- **Desktop 으로 옮기기**: 합친 PNG 만 옮기고 원본 두 장은 지운다. Claude Code 를 연 작업 폴더에서 실행하고, 작업 폴더에 사본을 남기지 않는다.
  ```bash
  SRC=.playwright-mcp/final_test
  DEST=~/Desktop/final_test_$(basename "$(git rev-parse --show-toplevel)")_$(date +%Y%m%d-%H%M)
  ls "$SRC"/pair/*.png >/dev/null && mkdir -p "$DEST" && mv -n "$SRC"/pair/*.png "$DEST"/ && rmdir "$SRC"/pair && rm -r "$SRC" && ls "$DEST"
  ```
  ```
  ~/Desktop/final_test_<프로젝트>_<YYYYMMDD-HHmm>/
  ├── 01_<화면>_1440.png   # 한 장 안에 왼쪽 변경 전 · 오른쪽 변경 후(바뀐 곳에 자홍색 테두리)
  ├── 01_<화면>_375.png
  └── 02_<화면>_android.png  # 앱 화면 (기기 이름이 폭 자리에)
  ```

### 5. 판정
- 모든 항목을 `PASS` / `FAIL` / `SKIP(사유)` 로 기록한다. "대충 됨"은 없다.
- **FAIL 이 하나라도 있으면**:
  - 재현 조건(URL, 요청, 응답 코드/본문 요약)을 정리한다.
  - 심각도 분류: `P0` 서비스 불가·데이터/보안/결제 영향 → 롤백 권고 / `P1` 핵심 기능 오동작 → 핫픽스 권고 / `P2` 부분·시각 이슈 → 후속 티켓.
  - 원인 분석이 필요하면 `/root_cause` 로 넘긴다 (이 커맨드 안에서 수정하지 않는다).
- `SKIP` 은 실패가 아니지만 보고에 반드시 사유를 남긴다 (예: 쓰기 동작 미승인, 테스트 계정 없음).

### 6. 보고 (아래 형식 그대로 출력)

```
## 최종 테스트 결과: ✅ 배포 OK / ⚠️ 조건부 OK / ❌ 롤백·핫픽스 필요

- 대상: <운영 URL> / 커밋 <sha> (<since>..HEAD, N개 커밋)
- 실행 시각: YYYY-MM-DD HH:mm

| 구분 | 항목 | 결과 | 근거 (명령 / 상태코드 / 응답시간) |
|------|------|------|------|
| 스모크 | ... | PASS | ... |
| 회귀-자동 | pytest | PASS | 132 passed |
| 회귀-수동 | ... | FAIL(P1) | ... |
| 화면 비교 | 글 목록 1440 | PASS | 01_posts_1440.png — 카드 간격만 변경 |
| 화면 비교 | 글 목록 android | PASS | 02_posts_android.png — 변경 전 빌드 <sha>, 로컬 서버 · 시험 계정 |

- 화면 변경 스크린샷: ~/Desktop/final_test_<프로젝트>_<YYYYMMDD-HHmm>/ (N 묶음, 변경 전 커밋 <sha> / 확인 못 함) / 화면 변경 없음
- 실패 항목 재현 조건: ...
- SKIP 항목과 사유: ...
- 권고 조치: 롤백 / 핫픽스 / 후속 티켓 / 없음
```

---

## 금지 사항
- 실행하지 않은 항목을 PASS 로 적는 것. 근거 칸이 빈 PASS 는 무효.
- "아마 괜찮을 것" 같은 미검증 판정.
- 동의 없이 운영에 쓰기 요청을 보내거나 부하를 주는 것.
- 특정 호스트만 막아 두고 다른 호스트로 나가는 쓰기(조회수·방문 통계 포함)를 놓치는 것.
- 빌드·lint·타입체크 통과만으로 회귀 PASS 처리하는 것.
- 한쪽만 찍었거나 경로·폭·상태가 다른 두 장을 한 묶음으로 합치는 것.
- 앱 화면이 바뀌었는데 브라우저로 못 연다는 이유로 SKIP 하는 것. 에뮬레이터·시뮬레이터가 모두 없을 때만 SKIP 이다.
- 앱 빌드를 운영 서버나 실제 사용자 계정에 로그인시켜 찍는 것.
- FAIL 을 발견하고 이 커맨드 안에서 운영 코드를 수정·재배포하는 것.
