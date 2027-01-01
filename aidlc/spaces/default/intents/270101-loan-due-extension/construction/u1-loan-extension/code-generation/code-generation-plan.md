# 구현 계획: 대여 기한 연장

## Summary

- Builds: 이미 만든 연장 기능에서 게이트가 막은 두 가지를 고친다(Step 25~28). 화면의 동작과 API는 바뀌지 않는다
- Touches: `frontend/src/api.ts`, `frontend/src/App.test.tsx`, `backend/tests/test_extensions.py`. 모두 합쳐 10줄 안팎이다
- Tests: 새 테스트는 없다. 지금 있는 91건과, `main`에 있던 테스트 44건이 바뀐 코드에서 모두 통과해야 한다

## 바꾸는 것

| 파일 | 바꾸는 것 |
|---|---|
| `backend/app/models.py` | `LoanExtension`(테이블 `loan_extensions`)과 `Loan`에서 그 기록으로 가는 연결 |
| `backend/app/schemas.py` | 연장 요청 `LoanExtend`, 대여 응답의 `extended` |
| `backend/app/services.py` | `extend_loan`과 연장 조건 검사, `list_loans`가 기록도 함께 읽기 |
| `backend/app/main.py` | `POST /api/loans/{loan_id}/extend`, `_loan_read`의 `extended` |
| `backend/tests/test_extensions.py` | 새 파일. 연장의 서버 테스트 |
| `frontend/src/api.ts` | `Loan.extended`(선택 항목), `extendLoan` |
| `frontend/src/RequestForm.tsx` | 30일을 이름 있는 값으로 꺼내 연장 입력과 함께 쓴다. 동작은 그대로다 |
| `frontend/src/LoanTable.tsx` | 연장 입력과 안내, "(연장함)" |
| `frontend/src/Dashboard.tsx` | 연장 동작 연결 |
| `frontend/src/App.test.tsx` | 연장 화면 테스트. 기존 예시 대여 `LOAN`은 그대로 둔다 |
| `README.md` | "업무 규칙"에 연장 규칙 한 줄. 업무 규칙이 바뀌면 README도 같은 PR에서 고친다는 팀 규칙에 따른다 |

새 의존성, 설정 파일, 배포 파일은 바꾸지 않는다. 기존 테이블도 바꾸지 않는다.

## 새로 저장하는 데이터

테이블은 `loan_extensions` 하나다. 모든 열이 요구사항에서 나왔다.

| 열 | 내용 | 근거 |
|---|---|---|
| `id` | 기본 키 | 기록 한 건에 필요한 열 |
| `loan_id` | 연장한 대여. `loans.id`를 가리키며, 유일 인덱스로 대여 하나에 기록을 하나로 막는다 | FR2.5, NFR1, BR2.3 |
| `previous_due_date` | 연장하기 직전의 기한 | FR3.1 |
| `new_due_date` | 새 기한 | FR3.1 |
| `extended_by_id` | 연장한 사람. `users.id`를 가리킨다 | FR3.1 |
| `extended_at` | 연장을 요청받은 시각(UTC) | FR3.1 |

유일 조건은 테이블의 제약이 아니라 따로 만드는 인덱스로 둔다. 나중에 횟수를 바꿀 때 데이터를 옮기지 않고 지울 수 있다.

## 연장 요청이 처리되는 방식

검사 순서와 문장은 `functional-spec.md`의 "거절" 표 그대로다. 저장할 때 막히는 길은 둘이고, 이유를 찾지 못했을 때의 응답이 서로 다르다.

| 막힌 곳 | 하는 일 | 이유를 찾으면 | 찾지 못하면 |
|---|---|---|---|
| 기한 바꾸기가 0건이다(그 사이 대여가 바뀜) | 되돌리고 다시 읽어 같은 조건을 검사한다 | 그 이유로 거절 | 409 "이미 처리되었거나 처리할 수 없는 상태입니다" |
| DB의 제약이 기록 저장을 막았다 | 되돌리고 다시 읽어 같은 조건을 검사한다 | 그 이유로 거절 | 원래 오류를 그대로 올린다(500) |

두 길이 함께 쓰는 것은 조건 검사뿐이다. 그 밖의 저장 실패는 잡지 않아 500이 된다.

## Steps

테스트를 먼저 쓴다. 테스트를 쓴 단계에서는 실패한 출력을 확인하고 기록한다. 이미 통과하는 테스트가 있으면 이유를 함께 적는다. 팀 규칙에 따라 서버 테스트가 모두 HTTP 요청으로 하는 것이라서 업무 규칙과 API를 층이 아니라 요구사항 묶음으로 나눴다.

### 준비

- [x] **Step 1. 테스트 실행 확인** — 코드를 바꾸기 전에 `unit-test-instructions.md`의 "시작하기 전에" 명령을 돌려 지금 있는 테스트가 통과하는지 본다. 지금 코드가 만드는 테이블 문장(`sqlite_master`)을 뽑아 Step 2에서 쓴다. 파일 구조와 설정은 바꿀 것이 없다.

### 데이터 모델 (US1.3, US3.1)

- [x] **Step 2. Red** — `test_extensions.py`를 만들고 두 가지를 쓴다.
  - 전에 만든 DB로 시작하면 새 테이블만 생기고 기존 테이블과 대여는 그대로다(AC1.3.1)
  - 한 대여의 두 번째 기록을 DB가 받지 않는다(BR2.3)
- [x] **Step 3. Green** — `LoanExtension`(위 표의 열 여섯 개와 `loan_id`의 유일 인덱스)과 `Loan.extension` 연결을 더한다.
- [x] **Step 4. Refactor** — 통과하는 채로 이름과 모양을 주변 코드에 맞춘다.

### 대여 조회 (US3.1, NFR5)

- [x] **Step 5. Red** — 두 가지를 쓴다.
  - 대여 응답에 `extended`만 늘고, 연장하지 않은 대여는 거짓이다(FR3.2, NFR4.4)
  - 대여가 1건일 때와 20건일 때 목록의 질의 횟수가 같다(NFR5.1)
- [x] **Step 6. Green** — `LoanRead.extended`, `_loan_read`, `list_loans`의 `joinedload`를 더한다.
- [x] **Step 7. Refactor** — 통과하는 채로 정리한다.

### 연장과 권한 (US1.1, US1.2, US3.1)

- [x] **Step 8. Red** — 여덟 가지를 쓴다.
  - 빌린 사람이 연장하면 기한만 바뀌고 상태, 수량, 대여 가능 수량은 그대로다(AC1.1.1)
  - 새 기한의 다음 날부터 연체다(AC1.1.4)
  - 관리자가 남의 대여와 자기 대여를 연장한다(AC1.2.1, AC1.2.2)
  - 기록에 이전 기한, 새 기한, 연장한 사람, 시각이 남는다(AC3.1.1)
  - 목록에서 연장한 대여와 아닌 대여가 구분된다(AC3.1.4)
  - 로그인하지 않으면 401이다(AC2.1.6)
  - 남의 대여와 없는 대여의 응답이 코드와 내용까지 같다. 올바른 요청과 잘못된 요청(날짜 빠짐, 빈 문자열, 날짜가 아닌 값) 모두에서 비교한다(AC1.2.4, NFR4.2)
  - 날짜가 없거나 날짜가 아니면 422이고 대여는 그대로다(NFR4.3)
- [x] **Step 9. Green** — `LoanExtend{due_date}`, `extend_loan`, `POST /api/loans/{loan_id}/extend`를 더한다. 볼 수 있는 대여인지는 반납이 쓰는 `_get_visible_loan`으로 확인한다. 기한 변경과 기록을 한 번에 저장한다.
- [x] **Step 10. Refactor** — 통과하는 채로 정리한다.

### 제한과 거절 이유 (US2.1, US2.2, US2.3)

- [x] **Step 11. Red** — 일곱 가지를 쓴다. 거절하는 경우마다 코드, 문장, 기한이 그대로인지, 기록이 생기지 않았는지를 함께 본다(AC2.3.1, AC3.1.2).
  - 기한이 3월 20일이면 19일과 20일은 거절하고 21일은 받는다(AC2.1.1)
  - 오늘부터 30일 뒤는 받고 31일 뒤는 거절한다(AC2.1.2)
  - 30일을 서울 날짜로 센다. 자정 1분 전에는 거절하고 자정이 지나면 받는다(AC2.1.3)
  - 누가 먼저 연장했든 두 번째는 거절한다(AC1.2.3, AC2.1.4)
  - 승인 대기, 반려, 반납 완료인 대여는 거절한다(AC2.2.1)
  - 기한이 오늘이면 연장하고 어제면 거절하며 연체로 남는다(AC2.2.2, AC2.3.3)
  - 여러 경우에 걸리면 정한 순서에서 가장 앞의 이유를 알린다(BR4.5)
- [x] **Step 12. Green** — 조건 검사를 `services.py`의 함수 하나에 모은다. 30일은 대여 신청과 같은 `MAX_LOAN_DAYS`를 쓴다.
- [x] **Step 13. Refactor** — 통과하는 채로 정리한다.

### 겹친 요청과 저장 실패 (US2.1, US2.2, US3.1)

- [x] **Step 14. Red** — 다섯 가지를 쓴다. 끼어드는 요청은 기한을 바꾸는 문장이 나가기 직전에 진짜 HTTP 요청이나 DB 변경을 끝내서 만든다.
  - 동시에 연장하면 하나만 성공하고 기한과 기록이 성공한 요청의 것이다(AC2.1.5)
  - 반납이나 다른 연장이 먼저 끝나면 그 이유로 거절하고 기한을 건드리지 않는다(AC2.2.3, NFR1.3)
  - 기록 없이 기한만 바뀌어 이유를 찾지 못하면 공통 문장(409)으로 거절한다(BR4.4)
  - 저장 직전에 기록이 먼저 생겼으면 "이미 연장한 대여입니다…"(409)이다(NFR2.2)
  - 중복이 아닌 제약 실패와 그 밖의 저장 실패는 500이고, 기한이 그대로이며 기록이 없다(AC3.1.3, NFR2.2)
- [x] **Step 15. Green** — "아직 대여 중이고 기한이 검사할 때와 같으면 바꾼다"를 한 문장으로 하고, 위의 "연장 요청이 처리되는 방식"대로 막힌 두 길을 처리한다.
- [x] **Step 16. Refactor** — 상태가 바뀌었을 때의 공통 문장을 `_change_status`와 함께 쓰도록 정리한다.

### 전에 만든 DB (US1.3)

- [x] **Step 17. 확인 테스트** — 전에 만든 DB의 대여를 연장하고, 앱을 다시 시작해도 연장한 내용이 남는지 쓴다(AC1.3.2, AC1.3.3). Step 3과 9의 코드로 이미 통과할 것이므로, `loan_extensions`를 만들지 않게 잠시 바꾸면 실패하는지 확인하고 되돌린다.

### 화면 (US1.1, US1.2, US2.2, US2.3, US3.1)

- [x] **Step 18. Red: 연장하기** — `App.test.tsx`에 다섯 가지를 쓴다. 현재 시각을 고정한다.
  - 날짜 범위가 기한 다음 날부터 30일 뒤까지이고, "한 번만 연장할 수 있습니다"가 입력의 설명으로 이어져 있다(AC1.1.2, UX7)
  - 날짜를 고르기 전에는 연장 버튼이 꺼져 있고, 연장하면 새 기한과 "(연장함)"이 보이며 입력과 안내가 사라진다(AC1.1.2, AC1.1.3)
  - 키보드만으로 연장한다(AC1.1.5, NFR6.2)
  - 관리자는 남의 대여도 연장한다(UX1)
  - 기한이 오늘인 대여에도 연장 입력이 있다(UX2)
- [x] **Step 19. Green** — `extendLoan`, `Loan.extended`, `LoanTable`의 연장 입력과 "(연장함)", `Dashboard`의 연결을 더한다. 반납 버튼 아래에 날짜 입력과 연장 버튼, 그 아래에 안내를 둔다.
- [x] **Step 20. Red: 감추기와 거절** — 다섯 가지를 쓴다.
  - 대여 중이 아니거나, 연체되었거나, 이미 연장했거나, 고를 날짜가 없는 대여에는 연장 입력과 안내가 없다(AC2.2.4)
  - "(연장함)"은 연장한 대여에만, 상태와 상관없이 보인다(UX3, UX4, UX5)
  - 거절되면 서버의 문장이 보이고, 고른 날짜가 남고, 목록을 다시 읽지 않는다(AC2.3.2, UX6)
  - 서버에 연결하지 못해도 고른 날짜가 남는다(BR6.6)
  - 처리하는 동안에는 연장 버튼이 꺼진다(BR6.2)
- [x] **Step 21. Green** — 실패한 테스트를 통과시킨다.
- [x] **Step 22. Refactor** — `RequestForm.tsx`의 30일을 이름 있는 값으로 꺼내 두 곳에서 쓴다. 통과하는 채로 정리한다.

### 마무리

- [x] **Step 23. 문서** — `README.md`의 "업무 규칙"에 연장 규칙을 더한다. 코드의 주석은 이유가 필요한 곳에만 한국어로 짧게 쓴다.
- [x] **Step 24. 전체 검사** — 승인받은 확인 명령으로 린트, 타입 검사, 전체 테스트를 통과시킨다. `git diff`로 계획에 없는 파일이 바뀌지 않았는지 본다.

### 게이트가 막은 것 고치기

Build and Test에서 게이트를 돌렸더니 코드에서 두 가지가 막혔다(`test-results.md`의 "Loop-back 1"). Step 1~24의 결과는 그대로 두고 이것만 고친다.

| 검사 | 막힌 까닭 | 고치는 방법 |
|---|---|---|
| G3 기존 테스트 | `Loan.extended`가 꼭 있어야 하는 항목이라, 이 항목이 없는 `main`의 화면 테스트가 타입 검사에서 실패한다 | 선택 항목으로 바꾼다. 값이 없으면 연장하지 않은 대여로 다룬다 |
| G6 취약점 | `test_extensions.py`가 테이블 이름을 끼워 넣어 SQL을 만든다 | 고정된 SQL 네 개를 쓴다 |

- [x] **Step 25. Red** — `main`의 `App.test.tsx`를 지금 코드와 함께 임시 폴더에서 `tsc`로 검사해 실패하는지 확인한다.
- [x] **Step 26. Green** — `api.ts`의 `extended`를 선택 항목으로 바꾸고 이유를 주석 한 줄로 적는다. `App.test.tsx`의 `LOAN`은 `main`의 모양으로 되돌리고, 연장 테스트의 `ON_LOAN`에 `extended: false`를 둔다. Step 25의 검사가 통과하는지 본다.
- [x] **Step 27. SQL 고치기** — `read_database`가 `users`, `items`, `login_sessions`, `loans`를 읽는 SQL 네 개를 글자 그대로 쓰게 한다. 비교하는 내용은 줄이지 않는다.
- [x] **Step 28. 전체 검사** — 승인받은 확인 명령으로 린트, 타입 검사, 전체 테스트를 통과시킨다. 게이트는 Build and Test에서 다시 돌린다.

서버는 `extended`를 늘 보낸다. 선택 항목으로 바꾸면 화면 코드에서 이 항목을 빠뜨려도 타입 검사가 알려 주지 않는다. 대신 "(연장함)"과 연장 입력을 확인하는 화면 테스트가 잡는다.

## 스토리와 단계

| 스토리 | 단계 |
|---|---|
| US1.1 빌린 직원이 연장한다 | 8~10, 18~19 |
| US1.2 관리자가 대신 연장한다 | 8~13, 18~19 |
| US1.3 전부터 빌린 비품도 연장한다 | 2~4, 17 |
| US2.1 연장에 한도가 있다 | 8~9, 11~16 |
| US2.2 연장할 수 없는 대여는 그대로 둔다 | 11~16, 20~21 |
| US2.3 거절된 이유를 안다 | 11~13, 20~21 |
| US3.1 연장한 기록이 남는다 | 2~10, 14~16, 20~21 |
| 스토리 없음(NFR5, NFR7) | 5~6, 24~28 |

## 여기서 하지 않는 것

- **요구사항과 테스트 잇기**(`.sdlc/trace.toml`, `.sdlc/requirements.toml`), 게이트, 커버리지 측정, 브라우저 확인 B1~B3은 다음 단계인 Build and Test에서 한다.
- **테스트용 표식**(`data-testid`)은 달지 않는다. 지금 화면 테스트가 이름과 역할로 요소를 찾고 있고, 그 이름을 지키는 것이 NFR6의 요구사항이다.
- 커밋과 푸시는 하지 않는다.

## Testing Contract

```json
{
  "version": 1,
  "methodology": "tdd",
  "source": "team",
  "ordering": "서버와 화면 모두, 요구사항마다 실패하는 테스트를 먼저 쓰고 그 테스트를 통과시키는 코드를 같은 변경에 넣는다.",
  "scope": "classic",
  "test_strategy": "standard",
  "project_type": "brownfield",
  "applicable_notes": [
    {
      "layer": "org",
      "text": "We treat tests as a first-class deliverable in every Bolt. The specific\nmethodology (TDD, BDD, ATDD, or classic test-after) is affirmed at\npractices-discovery and recorded in `team.md` under this heading with explicit\n`Methodology` and `Ordering` fields; Code Generation resolves those fields\nindependently from coverage, tooling, and scope notes.\n\nWhen no posture has been affirmed, our default per scope is:\n- **Methodology**: test-after\n- **Ordering**: implement each applicable testable layer, then write and run\n  that layer's tests.\n- `mvp`, `enterprise`, `feature`, `infra` add an 80% line-coverage\n  floor and CI execution before merge.\n- `bugfix`, `security-patch` add a targeted regression for the specific\n  bug/vulnerability and require the existing suite to remain green.\n- `express` uses the Minimal strategy: requirement-driven unit tests (one per\n  requirement, with a happy-path floor per component); existing tests remain\n  green.\n- `poc`, `refactor`, `workshop`, `classic` add no extra new-test floor and require the\n  existing suite to remain green.\n\nThe active `Test Strategy` still applies in every scope and determines test\nvolume/types. Scope floors are additive; they never reduce or replace the\nselected strategy.\n\nBuild and Test verifies defined coverage floors and affirmed quality targets;\nthey may not be weakened to make a step pass.\n\nAffirm a stricter posture in `team.md` if the team commits to one."
    },
    {
      "layer": "team",
      "text": "- **Methodology**: tdd\n- **Methodology evidence**: `team.md`의 \"Test-first habits\" 규칙이 이미 테스트를 먼저 쓰도록 정하고 있고, 이를 서버와 화면에 모두 적용하기로 사람이 정했다(2027-01-01).\n- **Ordering**: 서버와 화면 모두, 요구사항마다 실패하는 테스트를 먼저 쓰고 그 테스트를 통과시키는 코드를 같은 변경에 넣는다.\n- 서버는 HTTP 요청과 실제 SQLite 파일로 시험하고, 가짜로 바꾸는 것은 시계뿐이다. 권한, 경계값, 동시 처리는 서버 테스트에서 확인한다.\n- 화면은 `fetch`의 응답을 정해 놓고 사용자가 하는 동작으로 시험한다. 화면과 서버를 함께 띄우는 자동 테스트는 지금 없다.\n- PR을 올리기 전에 `backend`에서 `uv run ruff check . && uv run mypy && uv run pytest`를, `frontend`에서 `npm run typecheck && npm test`를 통과시킨다.\n- 커버리지 하한은 게이트의 기준을 따른다: 변경한 줄 80%, 변경한 분기 70%, 전체 하락 1.0 이내."
    }
  ],
  "obligations": {
    "strategy": "standard",
    "strategy_volume": [
      "Five to eight tests per component.",
      "Unit tests plus integration tests for key boundaries.",
      "Add E2E, performance, or security tests when requirements demand them."
    ],
    "scope_floor": [
      "Keep the existing test suite green.",
      "This scope adds no extra new-test floor beyond the selected test strategy."
    ],
    "combination_rule": "Apply every selected-strategy obligation and every scope-floor obligation; neither replaces the other, and a targeted scope regression may add the narrowest necessary test type beyond the strategy default."
  },
  "plan_profile": {
    "methodology": "tdd",
    "runner_step": "Verify the existing test runner/configuration and record the exact unit-scoped command.",
    "runner_ready_before_first_test": true,
    "testable_layers": [
      "Data model / database behavior",
      "Repository / data access",
      "Business logic",
      "API / endpoint",
      "Frontend behavior"
    ],
    "steps": [
      "Project structure and production configuration skeleton.",
      "Verify the existing test runner/configuration and record the exact unit-scoped command.",
      "Data model / database behavior - Red: write the failing tests and record the failing command output.",
      "Data model / database behavior - Green: implement only enough behavior to pass.",
      "Data model / database behavior - Refactor: improve the implementation while tests stay green.",
      "Repository / data access - Red: write the failing tests and record the failing command output.",
      "Repository / data access - Green: implement only enough behavior to pass.",
      "Repository / data access - Refactor: improve the implementation while tests stay green.",
      "Business logic - Red: write the failing tests and record the failing command output.",
      "Business logic - Green: implement only enough behavior to pass.",
      "Business logic - Refactor: improve the implementation while tests stay green.",
      "API / endpoint - Red: write the failing tests and record the failing command output.",
      "API / endpoint - Green: implement only enough behavior to pass.",
      "API / endpoint - Refactor: improve the implementation while tests stay green.",
      "Frontend behavior - Red: write the failing tests and record the failing command output.",
      "Frontend behavior - Green: implement only enough behavior to pass.",
      "Frontend behavior - Refactor: improve the implementation while tests stay green.",
      "Environment/build configuration.",
      "Documentation and traceability."
    ]
  },
  "input_sha256": "sha256:4daffe4b8525503ca9986053485b8d7dbd60c9d854b80cc074def1f4073d8a18",
  "contract_sha256": "sha256:fe9557db6cdcff0f1735e2fb25e360e0ad2e2d7d2dfbcb4df3328b5a20c83061"
}
```
