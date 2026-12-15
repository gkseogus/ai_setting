# Mobile Global Conventions

모든 모바일 프로젝트(Flutter/Dart)에 적용되는 글로벌 코딩 컨벤션.
절 구성과 규칙의 취지는 프론트엔드 컨벤션과 같고, 표기는 Dart 관례(Effective Dart, `flutter_lints`)를 따른다.

---

## 1. 폴더 구조

```
lib/
├── main.dart             # 진입점 (초기화 + runApp)
├── app/                  # MaterialApp, 라우팅, 하단 탭 셸
├── core/                 # 여러 기능이 함께 쓰는 코드
│   ├── api/              # API 클라이언트 (ApiClient, ApiException)
│   ├── theme/            # 색상·테마 (AppColors, AppTheme)
│   ├── widgets/          # 범용 위젯 (버튼, 다이얼로그, 로딩/에러/빈 상태)
│   ├── utils/            # 유틸리티 함수
│   ├── [domain]/         # 전역 상태·서비스 (auth/, push/ 등)
│   └── config.dart       # 빌드 환경값 (--dart-define)
├── features/             # 기능(화면) 단위 폴더
│   └── [feature]/        # 기능별 그룹 (post/, persona/, comment/)
│       ├── post_screen.dart      # 화면
│       ├── post_card.dart        # 이 기능 전용 위젯
│       ├── post_api.dart         # API 호출 함수
│       ├── post_models.dart      # 모델
│       ├── post_texts.dart       # 상수, 라벨 맵, 문구
│       └── post_controller.dart  # 상태 (필요할 때만)
└── l10n/                 # 다국어 지원
```

- 코드는 **기능 단위**로 그룹핑한다. 화면 전용 코드는 해당 기능 폴더에 두고, 두 곳 이상이 쓰게 되면 `core/` 로 옮긴다.
- 상수(`*_texts.dart`)와 모델(`*_models.dart`)은 위젯 파일과 분리하여 관리한다.
- 파일이 많은 기능은 `widgets/`·`view/` 같은 하위 폴더로 묶을 수 있다. 이미 하위 폴더 구조로 자리 잡은 저장소는 옮기지 않고 그 구조를 유지한다.

프론트엔드 폴더와의 대응:

| 프론트엔드 (`src/`) | 모바일 (`lib/`) |
|---------------------|-----------------|
| `app/` (페이지) | `features/[feature]/*_screen.dart` |
| `components/ui/`, `components/layout/` | `core/widgets/` |
| `components/[feature]/` | `features/[feature]/` 의 위젯 파일 |
| `api/` | `core/api/` + `features/[feature]/*_api.dart` |
| `hooks/`, `stores/` | `*_controller.dart`, `core/[domain]/*_store.dart` |
| `lib/` | `core/utils/` |
| `types/` | `*_models.dart` |
| `contents/` | `*_texts.dart` |
| `styles/` | `core/theme/` |
| `i18n/` | `l10n/` |

---

## 2. 상수 분리

위젯 내 상수(라벨 맵, 옵션 목록, 문구, 한도 값 등)는 `*_texts.dart` 파일에 `Texts` 클래스로 별도 관리한다.
기능 전용 상수는 해당 기능 폴더에, 여러 기능이 함께 쓰는 상수는 `core/` 의 해당 폴더에 둔다.

```
lib/features/post/post_texts.dart          # 포스트 화면 문구·라벨
lib/features/settings/settings_texts.dart  # 설정 화면 문구·옵션
lib/core/push/push_texts.dart              # 여러 화면이 쓰는 푸시 문구
```

```dart
// Bad - 위젯 파일 안에 상수 인라인 정의
const _statusLabels = {'draft': '임시저장', 'published': '게시됨'};

class PostCard extends StatelessWidget { ... }

// Good - *_texts.dart 로 분리
// lib/features/post/post_texts.dart
class PostTexts {
  static const title = '포스트';
  static const emptyList = '아직 게시된 포스트가 없습니다.';
  static const loadError = '포스트를 불러오지 못했습니다.';
  static const save = '저장';
  static const statusLabels = {'draft': '임시저장', 'published': '게시됨'};
  static const maxTitleLength = 60;
}
```

> 색상은 `Texts` 가 아니라 `core/theme/` 의 `AppColors` 에 둔다(§12). `core/config.dart` 의 빌드 환경값은 상수가 아니므로 옮기지 않는다.

---

## 3. 화살표 함수

**식 하나로 끝나는 함수, 메서드, getter, 콜백**은 화살표(`=>`)로 작성한다. 문장이 둘 이상이면 블록 본문을 쓴다.
**`build` 메서드**는 블록 본문을 허용한다.

```dart
// 함수 · getter · 콜백 - 화살표 함수
Future<void> deletePost(String id) => _api.delete('/api/posts/$id');
bool get isEmpty => _posts.isEmpty;
onPressed: () => Navigator.of(context).pop(),

// build - 블록 본문 허용
@override
Widget build(BuildContext context) {
  return Scaffold(...);
}

// Bad - 식 하나인데 블록 본문
bool get isEmpty {
  return _posts.isEmpty;
}
```

`setState` 콜백에서 `Future` 를 대입할 때는 블록 본문을 쓴다. 화살표로 쓰면 콜백이 `Future` 를 반환해 디버그 모드에서 예외가 난다.

```dart
// Bad - 콜백이 Future 를 반환한다
setState(() => _posts = fetchPosts(1));

// Good
setState(() {
  _posts = fetchPosts(1);
});
```

---

## 4. 생명주기 메서드 위치

`State` 클래스는 **필드 → 생명주기 메서드 → 핸들러 → `build`** 순서로 선언한다. `build` 는 클래스 맨 아래에 둔다.
생명주기 메서드는 `initState` → `didChangeDependencies` → `didUpdateWidget` → `dispose` 순서로 한곳에 모은다.

```dart
class _PostFormScreenState extends State<PostFormScreen> {
  final _title = TextEditingController();
  bool _saving = false;

  // 생명주기 메서드는 필드 바로 아래
  @override
  void initState() {
    super.initState();
    _title.addListener(_onTitleChanged);
  }

  @override
  void dispose() {
    _title.dispose();
    super.dispose();
  }

  // ... handlers ...

  // build 는 맨 아래
  @override
  Widget build(BuildContext context) {
    return TextField(controller: _title, enabled: !_saving);
  }
}
```

- `initState` 에서 만든 컨트롤러·리스너·타이머·구독은 `dispose` 에서 반드시 해제한다.
- `await` 뒤에 `setState` 나 `context` 를 쓰기 전에 `mounted` 를 확인한다.

```dart
Future<void> _save() async {
  setState(() => _saving = true);
  await createPost(title: _title.text);
  if (!mounted) return;
  Navigator.of(context).pop();
}
```

---

## 5. import 절대경로

`lib/` 안의 파일은 `package:앱이름/` 절대경로로만 import 한다. `../` 등 상대경로 사용 금지.

```dart
// Bad
import '../../core/api/api_client.dart';
import 'post_models.dart';

// Good
import 'package:my_app/core/api/api_client.dart';
import 'package:my_app/features/post/post_models.dart';
```

설정 필요:
- `analysis_options.yaml`: `linter.rules` 에 `always_use_package_imports: true` 추가
- 기존 상대경로는 `dart fix --apply --code=always_use_package_imports` 로 일괄 변환

`test/` 에서 `lib/` 를 가져올 때도 `package:` 를 쓴다. `test/helpers/` 처럼 `test/` 안의 파일은 `package:` 로 가리킬 수 없으므로 상대경로를 허용한다.

---

## 6. 타입 네이밍

클래스·enum 은 `PascalCase`, 파일은 `snake_case` 로 쓰고 위젯 파일명은 위젯 클래스명과 맞춘다 (`post_card.dart` ↔ `PostCard`).
클래스에는 **역할 접미사**를 붙인다.

| 종류 | 접미사 | 예시 |
|------|--------|------|
| 화면 | `Screen` | `PostScreen` (`post_screen.dart`) |
| 바텀시트 / 다이얼로그 | `Sheet` / `Dialog` | `PostFilterSheet`, `PostDeleteDialog` |
| 상수 묶음 | `Texts` | `PostTexts` (`post_texts.dart`) |
| 화면 상태 | `Controller` | `PostController` (`post_controller.dart`) |
| 전역 상태 | `Store` | `UserStore` (`user_store.dart`) |
| 서비스 (인증, 푸시 등) | `Service` | `AuthService`, `PushService` |
| 모델 | 없음 (단수 명사) | `Post`, `Comment` (`post_models.dart`) |
| enum | 없음, 값은 `lowerCamelCase` | `enum PostStatus { draft, published }` |

```dart
// Bad
class PostPage extends StatelessWidget { ... }   // 화면인데 Screen 이 아님
class PostData { ... }                           // 모델에 불필요한 접미사
enum PostStatus { DRAFT, PUBLISHED }

// Good
class PostScreen extends StatelessWidget { ... }
class Post { ... }
enum PostStatus { draft, published }
```

- 모델은 `final` 필드와 `const` 생성자로 불변으로 만들고, JSON 변환은 `fromJson` factory 에 둔다.
- 웹의 `Face`/`Type` 접미사는 붙이지 않는다 (Dart 는 데이터 모양을 `interface`/`type` 으로 나누지 않고 모두 `class` 로 선언한다). 웹 타입에 대응하는 모델은 접미사만 뗀 이름으로 맞춘다 (`PostFace` ↔ `Post`, `StepStatusType` ↔ `StepStatus`).
- 이미 다른 역할 이름(`Repository`, `ViewModel` 등)으로 자리 잡은 저장소는 그 이름을 유지한다. 새 저장소는 위 표로 시작한다.

---

## 7. 상수 네이밍

모든 상수는 `lowerCamelCase` 로 작성한다. Dart 는 `UPPER_SNAKE_CASE` 상수를 린트(`constant_identifier_names`)로 금지한다.

```dart
// Bad
const STEP_DESCRIPTIONS = { ... };
const DEFAULT_PAGE_SIZE = 20;

// Good
const stepDescriptions = { ... };
const defaultPageSize = 20;
```

웹 `src/contents/` 의 상수와 같은 값이면 이름만 바꿔 대응시킨다 (`POST_STATUS_LABELS` ↔ `PostTexts.statusLabels`).

---

## 8. 위젯 분리 (1파일 1위젯)

하나의 파일에는 하나의 위젯만 존재해야 한다 (`StatefulWidget` 과 그 `State` 는 한 쌍으로 같은 파일). 인라인 위젯은 같은 디렉터리에 별도 파일로 분리한다.
위젯 트리 조각을 `Widget _buildXxx()` 메서드로 쪼개지 않는다. 위젯 클래스로 분리한다.

```
// Bad - post_screen.dart 안에 _PostHeader, _PostCard 클래스와 _buildFooter() 메서드가 함께 존재

// Good
lib/features/post/
├── post_screen.dart  # PostScreen 만 존재
├── post_header.dart  # 분리된 인라인 위젯
├── post_card.dart    # 분리된 인라인 위젯
└── post_footer.dart  # 분리된 인라인 위젯
```

분리한 위젯은 `const` 생성자를 선언하고, 호출부에도 `const` 를 붙인다.

---

## 9. 상태 관리 규칙

### 네이밍
- 화면에서 분리한 상태 클래스: 리소스명 + `Controller` (예: `PostController`, `CommentController`)
- 앱 전역 상태 클래스: 리소스명 + `Store` (예: `UserStore`, `BookmarkStore`)

### 구조
- 하나의 상태 클래스는 **단일 책임**을 가진다. 여러 관심사를 하나에 합치지 않는다.
- 상태는 getter 로만 노출하고, 변경은 메서드로만 한다. getter 와 메서드의 타입을 명시한다.
- 화면 하나에서만 쓰는 단순한 상태는 `State` 와 `setState` 로 끝낸다. 상태 클래스를 따로 만들지 않는다.
- 상태 관리 패키지(Provider, Riverpod, Bloc 등)를 새로 넣지 않는다. Flutter 기본 기능(`ChangeNotifier`·`ValueNotifier` + `ListenableBuilder`·`ValueListenableBuilder`)으로 작성한다. 이미 패키지를 쓰는 저장소는 그 패키지를 유지한다.

```dart
// Bad - 여러 책임이 섞인 상태 클래스
class PostPageController extends ChangeNotifier {
  // 포스트 조회 + 댓글 조회 + 좋아요 + 북마크 전부 포함
}

// Good - 단일 책임
class PostController extends ChangeNotifier { ... }
class CommentController extends ChangeNotifier { ... }
class BookmarkStore extends ChangeNotifier { ... }
```

```dart
// lib/features/post/post_controller.dart
class PostController extends ChangeNotifier {
  List<Post> _posts = const [];
  List<Post> get posts => _posts;

  bool _loading = false;
  bool get loading => _loading;

  Future<void> load() async {
    _loading = true;
    notifyListeners();
    try {
      _posts = await fetchPosts(1);
    } finally {
      _loading = false;
      notifyListeners();
    }
  }
}
```

### 파일 위치
- 범용(전역) 상태: `lib/core/[domain]/`
- 특정 기능 전용 상태: 해당 기능 폴더

---

## 10. API 호출 규칙

### 폴더 구조

공통 클라이언트는 `lib/core/api/` 에 두고, API 호출 함수는 기능 폴더의 `*_api.dart` 에 **관심사별로 파일을 분리**하여 관리한다.

```
lib/core/api/
└── api_client.dart            # ApiClient, ApiException
lib/features/
├── auth/auth_api.dart         # 인증 관련 API
├── post/post_api.dart         # 포스트 관련 API
├── comment/comment_api.dart   # 댓글 관련 API
└── user/user_api.dart         # 유저 관련 API
```

### API 클라이언트

모든 서버 호출은 `ApiClient` 를 거친다. base URL, 인증 헤더, 타임아웃, 공통 에러 처리(§11)는 `ApiClient` 한 곳에서만 한다.
테스트가 가짜로 바꿔 끼울 수 있도록 `ApiClient.instance` 에 `@visibleForTesting` setter 를 둔다(§14).
서버 주소·키 같은 환경값은 `lib/core/config.dart` 에서 `String.fromEnvironment` 로만 읽는다 (`--dart-define-from-file`). 코드에 하드코딩하지 않고, 실제 값이 든 파일은 커밋하지 않는다.

```dart
// lib/core/config.dart
class AppConfig {
  static const apiBaseUrl = String.fromEnvironment('API_BASE_URL');
}
```

### API 함수 작성

API 함수는 `ApiClient` 로 호출하며, 반환 타입을 명시한다. JSON 을 모델로 바꾸는 일은 API 함수에서 끝낸다. 화면에 `Map<String, dynamic>` 을 넘기지 않는다.

```dart
// lib/features/post/post_api.dart
import 'package:my_app/core/api/api_client.dart';
import 'package:my_app/features/post/post_models.dart';

ApiClient get _api => ApiClient.instance;

Future<List<Post>> fetchPosts(int page) async {
  final json = await _api.get('/api/posts', query: {'page': '$page'}) as List<dynamic>;
  return [for (final item in json) Post.fromJson(item as Map<String, dynamic>)];
}

Future<Post> fetchPostBySlug(String slug) async =>
    Post.fromJson(await _api.get('/api/posts/$slug') as Map<String, dynamic>);

Future<void> createPost({required String title}) => _api.post('/api/posts', body: {'title': title});
```

### 화면에서 호출

화면은 API 함수를 **`FutureBuilder` 또는 상태 클래스(§9)로 감싸서** 사용한다. `build` 안에서 API 함수를 직접 호출하지 않는다. `Future` 는 필드에 보관한다.

```dart
// lib/features/post/post_screen.dart
class _PostScreenState extends State<PostScreen> {
  late Future<List<Post>> _posts = fetchPosts(1);

  void _reload() => setState(() {
    _posts = fetchPosts(1);
  });

  @override
  Widget build(BuildContext context) {
    return FutureBuilder<List<Post>>(
      future: _posts,
      builder: (context, snapshot) { ... },
    );
  }
}
```

### 변경 호출

생성·수정·삭제가 성공하면 관련 목록을 다시 불러온다. 실패는 `ApiException` 으로 받아 사용자에게 알린다.

```dart
Future<void> _delete(String id) async {
  try {
    await deletePost(id);
    if (!mounted) return;
    _reload();
  } on ApiException catch (e) {
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(e.message)));
  }
}
```

### 금지 사항

```dart
// Bad - 화면에서 http 직접 호출
final res = await http.get(Uri.parse('https://api.example.com/posts'));

// Bad - build 안에서 Future 생성 (다시 그릴 때마다 재요청)
FutureBuilder(future: fetchPosts(1), builder: ...);

// Good - API 함수 + 필드에 보관한 Future
FutureBuilder(future: _posts, builder: ...);
```

---

## 11. 에러/로딩 패턴

로딩·에러·빈 상태 위젯은 `lib/core/widgets/` 에 공용으로 두고 모든 화면이 함께 쓴다.

### 로딩 상태
- 스켈레톤 UI를 기본으로 사용한다. 스피너(`CircularProgressIndicator`)보다 스켈레톤을 우선한다.
- 로딩 영역의 크기와 레이아웃은 실제 콘텐츠와 동일하게 맞춘다.

```dart
// Bad
if (snapshot.connectionState != ConnectionState.done) {
  return const Center(child: CircularProgressIndicator());
}

// Good
if (snapshot.connectionState != ConnectionState.done) {
  return const SkeletonList(count: 4, itemHeight: 72);
}
```

### 에러 상태
- 사용자에게 보여주는 에러 메시지는 기술 용어를 사용하지 않는다.
- 재시도 가능한 경우 재시도 버튼을 제공한다.

```dart
// Bad
if (snapshot.hasError) return Text('${snapshot.error}');

// Good
if (snapshot.hasError) {
  return ErrorRetry(message: PostTexts.loadError, onRetry: _reload);
}
```

### 빈 상태
- 데이터가 없을 때 빈 상태 UI를 반드시 제공한다.

```dart
if (posts.isEmpty) {
  return const EmptyState(message: PostTexts.emptyList);
}
```

### 새로고침
- 목록·조회 화면에는 당겨서 새로고침(`RefreshIndicator`)을 단다.

### API 에러 핸들링
- `ApiClient` 에서 공통 에러(401 토큰 갱신, 네트워크 끊김, 타임아웃, 500)를 처리하고 `ApiException` 으로 바꿔 던진다.
- 화면은 `ApiException.message` (사용자용 문구)만 보여 준다. `SocketException` 같은 원본 예외의 내용을 화면에 노출하지 않는다.
- 개별 화면에서만 필요한 처리(스낵바, 다이얼로그)는 해당 화면에서 한다.

---

## 12. 스타일링 규칙

### 테마 사용
- 색상은 `AppColors`, 공통 스타일(버튼·입력·카드·글꼴)은 `AppTheme` 의 `ThemeData` 에 정의한다 (`lib/core/theme/app_theme.dart`).
- 위젯마다 같은 스타일을 반복하지 않는다. 테마에 정의된 값은 위젯에서 다시 지정하지 않는다.

```dart
// Bad - 버튼마다 같은 스타일 반복
FilledButton(
  onPressed: _save,
  style: FilledButton.styleFrom(backgroundColor: AppColors.primary),
  child: const Text(PostTexts.save),
)

// Good - AppTheme 의 filledButtonTheme 을 그대로 사용
FilledButton(onPressed: _save, child: const Text(PostTexts.save))
```

### 인자 순서
- `child`/`children` 인자는 항상 마지막에 둔다 (`sort_child_properties_last`).

```dart
// Bad - child 가 앞에 있음
Padding(child: Text(title), padding: const EdgeInsets.all(16))

// Good
Padding(padding: const EdgeInsets.all(16), child: Text(title))
```

### 조건부 위젯
- 조건부 위젯은 컬렉션 `if` 를 사용한다. 빈 `SizedBox.shrink()` 나 빈 `Container()` 로 자리를 채우지 않는다.

```dart
// Bad
children: [Text(title), isOwner ? const EditButton() : const SizedBox.shrink()]

// Good
children: [Text(title), if (isOwner) const EditButton()]
```

### 색상 하드코딩 제한
- `Color(0x...)` 직접 생성은 **동적 값**(서버에서 받은 색상, 계산된 색 등)에만 사용한다.
- 정적 색상은 반드시 `AppColors` 를 사용한다.

```dart
// Bad - 정적 색상을 위젯에 하드코딩
Container(color: const Color(0xFF3A2C24))

// Good - 정적 색상은 AppColors
Container(color: AppColors.primary)

// Good - 동적 값에만 직접 생성
Container(color: Color(persona.primaryColor))
```

### 반응형 디자인
- 화면 크기를 고정 숫자로 가정하지 않는다. `Expanded`·`Flexible`·`LayoutBuilder` 로 남는 공간에 맞춘다.
- 화면 최상위는 `SafeArea` 로 노치·홈 인디케이터 영역을 피한다.
- 작은 화면이나 큰 글자 설정에서 넘치지 않도록, 내용이 길어질 수 있는 화면은 스크롤 가능하게 만든다.

```dart
// Bad - 특정 기기 폭을 가정
SizedBox(width: 390, child: PostCard(post: post))

// Good
Row(children: [Expanded(child: PostCard(post: post))])
```

---

## 13. 문서 업데이트

코드 변경 시 관련 문서를 **같은 작업 단위 안에서 함께 업데이트**한다. 문서 갱신을 별도 작업으로 미루지 않는다.

### 업데이트 대상
- `README.md`: 설치/실행 방법, 빌드 환경값, 빌드·배포 명령이 바뀌면 반드시 갱신한다.
- 위젯/상태 클래스 문서(`///` dartdoc): 생성자 인자·반환 타입·동작이 바뀌면 갱신한다.
- API 연동 문서: 엔드포인트, 요청/응답 형태가 바뀌면 앱 사용처 문서도 함께 갱신한다.
- 환경값 예시 파일(`config/*.example.json` 등): 새 환경값을 추가하면 즉시 반영한다. 실제 값은 넣지 않는다.
- 네이티브 설정(`android/`, `ios/`): 권한·딥링크·푸시 설정이 바뀌면 설정 방법과 실기기 확인 항목을 README 에 남긴다.

### 규칙
- 공개 위젯/상태 클래스/유틸의 시그니처가 바뀌면, 이를 사용하는 예시 코드가 문서에 있는 경우 함께 수정한다.
- 새 기능(화면, 주요 위젯)을 추가하면 사용법을 1개 이상 예시와 함께 문서화한다.
- 삭제/이름 변경된 심볼은 문서에서도 제거·수정한다. 죽은 예시를 남기지 않는다.

```
// Bad - 코드만 바꾸고 README의 환경값 설명은 그대로
// Good - API_BASE_URL 추가 시 README + config/local.example.json 동시 갱신
```

---

## 14. 테스트 코드

기능을 추가하거나 수정하면 **관련 테스트를 같은 커밋 범위에서 함께 추가·갱신**한다. 테스트 없이 "동작한다"고 보고하지 않는다.

### 도구
- 유닛/위젯: `flutter_test`.
- E2E: `integration_test` (`dev_dependencies` 에 `integration_test: sdk: flutter` 추가).
- 정적 분석: `flutter analyze` (0건 유지).

### 파일 위치 & 네이밍
- 유닛/위젯 테스트는 `test/`, E2E 는 `integration_test/` 에 두어 **유닛과 E2E를 구분**한다. `lib/` 안에 테스트 파일을 두지 않는다.
  - 유닛/위젯: `test/**` — `lib/` 구조를 미러링, `*_test.dart`
  - E2E: `integration_test/**` — `*_test.dart`
- 테스트 헬퍼(가짜 API, 가짜 플러그인)는 `test/helpers/` 에 둔다.

```
lib/features/post/post_card.dart
test/features/post/post_card_test.dart      # lib 구조 미러링
lib/core/api/api_client.dart
test/core/api/api_client_test.dart
integration_test/checkout_test.dart         # E2E
```

### 작성 규칙
- **동작 중심**으로 테스트한다. 구현 세부(private 필드 이름 등)가 아니라 사용자가 보는 결과·상호작용을 검증한다.
- finder 는 사용자에게 보이는 것 우선(`find.text`, `find.byTooltip`, `find.bySemanticsLabel`)으로 찾는다. `find.byKey` 는 대안이 없을 때만.
- API 호출은 `ApiClient` 를 가짜로 바꿔 끼워 목킹한다. 위젯 테스트에서 실제 네트워크나 플러그인(위치, 카메라, 푸시 등)을 타지 않는다.
- 최소 커버리지: 정상 흐름 + 에러 상태 + 빈 상태(§11 패턴) 각 1개 이상.
- 버그 수정 시 **해당 버그를 재현하는 회귀 테스트**를 반드시 추가한다.

```dart
// Good - 동작 중심
testWidgets('에러 시 재시도 버튼을 노출한다', (tester) async {
  useFakeApi((request) => const FakeResponse.error('서버 오류'));
  await tester.pumpWidget(const MaterialApp(home: PostScreen()));
  await tester.pumpAndSettle();

  expect(find.text('다시 시도'), findsOneWidget);
});
```

### 금지 사항
- 골든(스냅샷) 테스트로 검증을 대체하는 것(회귀 감지 보조 용도로만 허용).
- 테스트를 비활성화(`skip:`)한 채 커밋하는 것. 부득이하면 사유를 주석으로 남긴다.
- 분석(`flutter analyze`) 통과만으로 검증을 대체하는 것. 실제 동작을 테스트로 관찰해야 한다.
