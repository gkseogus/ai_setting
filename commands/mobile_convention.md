모바일(Flutter) 컨벤션을 적용하여 현재 프로젝트의 코드를 검토하고 위반 사항을 수정합니다.

## 컨벤션 파일
@{{AI_SETTING_DIR}}/template/mobile_conventions.md

## 작업 순서
1. 위 컨벤션 파일을 읽고 내용을 숙지합니다.
2. 현재 프로젝트의 lib/ 디렉토리를 탐색합니다. (Flutter 앱이 `mobile/` 같은 하위 폴더에 있으면 `pubspec.yaml` 이 있는 폴더 기준)
3. 컨벤션 위반 사항을 찾아 리스트업합니다.
4. 사용자에게 위반 사항을 보여주고 수정 여부를 확인합니다.
5. 승인된 항목에 대해 수정을 진행합니다.
6. flutter analyze && flutter test 실행하여 분석 0건·테스트 통과를 확인합니다.

## 주요 검사 항목
- 코드가 기능 단위(`features/[feature]/`)로 그룹핑되고 공용 코드는 `core/` 에, `*_texts.dart`·`*_models.dart` 가 위젯 파일과 분리되어 있는지 (폴더 구조)
- 상수(라벨 맵·옵션 목록·문구·한도 값)가 `*_texts.dart` 의 `Texts` 클래스에 분리되어 있는지
- 화살표 함수 규칙을 따르는지 (식 하나인 함수·getter·콜백은 `=>`, `build` 는 블록 본문 허용, `Future` 를 대입하는 `setState` 콜백은 블록 본문)
- `State` 클래스가 필드 → 생명주기 메서드 → 핸들러 → `build` 순서인지 (`build` 는 맨 아래)
- `initState` 에서 만든 컨트롤러·리스너·타이머를 `dispose` 에서 해제하고, `await` 뒤에 `mounted` 를 확인하는지
- import가 `package:` 절대경로를 사용하는지 (상대경로 금지, `always_use_package_imports`. `test/` 안의 헬퍼끼리는 상대경로 허용)
- 타입 네이밍이 역할 접미사(Screen/Sheet/Dialog/Texts/Controller/Store/Service)를 따르고 위젯 파일명이 `snake_case` 로 클래스명과 일치하는지, 모델이 불변(`final` 필드 + `const` 생성자)이고 `fromJson` 으로 변환하는지
- 상수가 lowerCamelCase인지 (UPPER_SNAKE_CASE 금지)
- 1파일 1위젯 원칙을 따르는지 (private 위젯 클래스·`Widget _buildXxx()` 메서드는 같은 디렉터리의 별도 파일로 분리, 분리한 위젯은 `const` 생성자)
- 상태 클래스가 Controller/Store 네이밍·단일 책임·getter 노출을 지키고, 상태 관리 패키지를 새로 넣지 않았는지
- 에러/로딩/빈 상태 UI가 있는지 (로딩은 스켈레톤 우선, 에러는 비기술 메시지+재시도, 원본 예외 내용 노출 금지, 목록은 당겨서 새로고침)
- 색상·공통 스타일이 `AppColors`/`AppTheme` 을 쓰는지 (`Color(0x...)` 직접 생성은 동적 값에만)
- `child`/`children` 인자가 마지막이고, 조건부 위젯이 컬렉션 `if` 인지
- 화면 크기를 고정 숫자로 가정하지 않고 `SafeArea`·`Expanded`/`LayoutBuilder` 로 대응하는지 (반응형)
- API 호출 함수가 기능 폴더의 `*_api.dart` 에 관심사별로 분리되어 있는지
- 모든 서버 호출이 `ApiClient` 를 거치고, API 함수가 반환 타입을 명시해 모델로 변환한 값을 돌려주는지
- 화면에서 `http`/`dio` 를 직접 호출하거나 `build` 안에서 API 함수를 호출하지 않는지 (`Future` 는 필드에 보관하거나 상태 클래스 경유)
- 생성·수정·삭제가 성공하면 관련 목록을 다시 불러오고, 실패는 `ApiException` 으로 받아 사용자에게 알리는지
- 서버 주소·키가 `lib/core/config.dart` 의 `String.fromEnvironment` 로만 읽히는지 (하드코딩·실제 값 커밋 금지)
- 코드 변경 시 관련 문서(README, 환경값 예시 파일, dartdoc, API 연동 문서, 네이티브 설정 안내)가 같은 작업 단위에서 갱신되었는지
- 기능 추가/수정 시 관련 테스트(위치는 컨벤션 14절: 유닛/위젯 `test/**` 가 `lib/` 구조 미러링, E2E `integration_test/**`)가 같은 커밋 범위에 추가·갱신되었는지 (버그 수정은 회귀 테스트 필수)
- 테스트가 `skip:` 으로 비활성화된 채 커밋되지 않았는지 (부득이하면 사유 주석 명시)
