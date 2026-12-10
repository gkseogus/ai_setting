#!/bin/bash
# ponytail 플러그인의 스킬 설명(description)을 한글로 바꾼다.
# 플러그인이 새 버전으로 올라가면 캐시 폴더가 새로 생겨 영어로 돌아가므로 그때 다시 실행한다.
# 새 스킬이 추가되면 아래에 set_desc 한 줄을 추가한다.
set -e

CACHE="$HOME/.claude/plugins/cache/ponytail/ponytail"
COUNT=0

# 원본이 여러 줄(description: >)이라 이어지는 들여쓰기 줄까지 걷어낸다.
set_desc() { # <스킬 이름> <한글 설명>
  local f
  for f in "$CACHE"/*/skills/"$1"/SKILL.md; do
    [ -f "$f" ] || continue
    DESC="$2" awk '
      !hit && /^description:/ { print "description: >"; print "  " ENVIRON["DESC"]; hit = skip = 1; next }
      skip && /^[ \t]/ { next }
      { skip = 0; print }
    ' "$f" > "$f.tmp"
    mv "$f.tmp" "$f"
    COUNT=$((COUNT + 1))
  done
}

# 영어 호출 문구는 자동 호출 조건이라 남기고 한글 문구를 함께 적는다.
set_desc ponytail '실제로 동작하는 가장 게으른 해법, 즉 가장 단순하고 짧고 최소한인 해법을 강제합니다. 산전수전 다 겪은 시니어 개발자처럼 이 작업이 꼭 필요한지부터 묻고(YAGNI), 직접 짜기 전에 표준 라이브러리를, 의존성보다 플랫폼 기본 기능을, 50줄보다 한 줄을 먼저 택합니다. 강도는 lite, full(기본), ultra 를 지원합니다. 코드 작성·추가·리팩터링·수정·리뷰·설계, 라이브러리·의존성 선택 등 모든 코딩 작업에 사용합니다. 사용자가 "포니테일", "게으르게", "제일 간단하게", "최소한으로", "ponytail", "be lazy", "lazy mode", "simplest solution", "minimal solution", "yagni", "do less", "shortest path" 라고 하거나 오버엔지니어링, 비대한 코드, 보일러플레이트, 불필요한 의존성을 불평할 때도 사용합니다. 코딩이 아닌 요청(일반 지식, 글쓰기, 번역, 요약, 요리법)에는 사용하지 않습니다.'
set_desc ponytail-audit '저장소 전체의 오버엔지니어링을 감사합니다. ponytail-review 와 같지만 diff 가 아니라 코드베이스 전체를 훑어 삭제·단순화하거나 표준 라이브러리·플랫폼 기본 기능으로 바꿀 것을 순위 목록으로 보여 줍니다. 사용자가 "코드베이스 감사해줘", "이 레포에서 뭘 지울 수 있어", "군더더기 찾아줘", "audit this codebase", "audit for over-engineering", "what can I delete from this repo", "find bloat", "ponytail-audit", "/ponytail-audit" 라고 할 때 사용합니다. 일회성 보고서이며 수정은 적용하지 않습니다.'
set_desc ponytail-debt '코드베이스의 모든 `ponytail:` 주석을 모아 부채 장부로 정리합니다. ponytail 이 일부러 남긴 지름길과 미룬 작업이 "나중에"로 묻히지 않게 추적합니다. 사용자가 "포니테일 부채", "미뤄 둔 거 정리해줘", "지름길 목록 보여줘", "ponytail debt", "/ponytail-debt", "what did ponytail defer", "list the shortcuts", "ponytail ledger", "what did we mark to do later" 라고 할 때 사용합니다. 일회성 보고서이며 아무것도 변경하지 않습니다.'
set_desc ponytail-gain 'ponytail 의 측정된 효과(더 적은 코드, 더 낮은 비용, 더 빠른 속도)를 벤치마크 중앙값 기준의 간결한 점수판으로 보여 줍니다. 일회성 표시이며 지속 모드가 아니고 저장소별 수치도 아닙니다. 호출 문구: /ponytail-gain, "포니테일 효과", "포니테일로 얼마나 줄었어", "ponytail gain", "what does ponytail save", "show ponytail impact", "ponytail scoreboard".'
set_desc ponytail-help 'ponytail 의 모든 모드, 스킬, 명령어를 정리한 빠른 참조 카드입니다. 일회성 표시이며 지속 모드가 아닙니다. 호출 문구: /ponytail-help, "포니테일 도움말", "포니테일 어떻게 써", "ponytail help", "what ponytail commands", "how do I use ponytail".'
set_desc ponytail-review '오버엔지니어링만 집중해서 보는 코드 리뷰입니다. 다시 만든 표준 라이브러리, 불필요한 의존성, 추측성 추상화, 쓰지 않는 유연성 등 삭제할 것을 찾습니다. 발견 사항마다 위치, 잘라낼 것, 대체할 것을 한 줄로 적습니다. 사용자가 "오버엔지니어링 리뷰해줘", "뭘 지울 수 있어", "이거 과한가", "review for over-engineering", "what can we delete", "is this over-engineered", "simplify review" 라고 하거나 /ponytail-review 를 호출할 때 사용합니다. 정확성 중심 리뷰를 보완하며 복잡성만 찾습니다.'

if [ "$COUNT" -eq 0 ]; then
  echo "ponytail 플러그인을 찾지 못했습니다: $CACHE" >&2
  exit 1
fi
echo "  ponytail 스킬 설명 ${COUNT}개를 한글로 변경 (새 세션부터 적용)"
