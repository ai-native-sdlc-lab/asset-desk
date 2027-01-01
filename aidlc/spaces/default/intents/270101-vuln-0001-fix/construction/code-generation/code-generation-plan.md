# 구현 계획: 남의 연장 기록 조회 막기 (VULN-0001)

## Summary

- Builds: 연장 기록 조회에 반납, 연장과 같은 권한 확인을 넣어, 빌린 사람과 관리자만 볼 수 있게 한다
- Touches: `backend/app/services.py`, `backend/app/main.py`, `backend/tests/test_extensions.py`, `README.md` 한 줄
- Tests: 서버 API 테스트 4개(5건)를 새로 쓴다. 그중 2개가 고치기 전 코드에서 취약점 때문에 실패하는 재현 테스트다. 지금 있는 서버 78건과 화면 17건은 그대로 통과해야 한다

## 원인

연장 기록 조회는 로그인만 확인하고, 누가 요청했는지를 `services.py`에 넘기지 않는다. 그래서 반납과 연장이 첫 줄에서 하는 확인(`_get_visible_loan`)을 할 수 없다.

## 바꾸는 것

| 파일 | 바꾸는 것 |
|---|---|
| `backend/app/services.py` | `get_extension`이 요청한 사람(`actor`)을 받고, `_get_visible_loan`으로 찾은 대여의 기록만 읽는다 |
| `backend/app/main.py` | 연장 기록 조회 경로가 로그인한 사용자를 `get_extension`에 넘긴다 |
| `backend/tests/test_extensions.py` | "연장 기록 조회" 구역 끝에 테스트 4개를 더한다. 지금 있는 테스트는 고치지 않는다 |
| `README.md` | 14행의 연장 기록 규칙에 누가 볼 수 있는지를 적는다. 요구사항 분석의 Q3에서 사람이 고른 것이다 |

고친 뒤의 `get_extension`은 이런 모양이다. 새 함수는 만들지 않는다.

```python
def get_extension(db: Session, actor: User, loan_id: int) -> LoanExtension:
    loan = _get_visible_loan(db, actor, loan_id)
    extension = db.scalar(
        select(LoanExtension)
        .options(joinedload(LoanExtension.extended_by))
        .where(LoanExtension.loan_id == loan.id)
    )
    if extension is None:
        raise NotFound("연장 기록이 없습니다")
    return extension
```

README 14행은 이렇게 바뀐다.

- 지금: 연장한 대여는 이전 기한과 새 기한, 연장한 사람과 시각을 조회할 수 있다.
- 뒤: 연장한 대여는 빌린 사람이나 관리자가 이전 기한과 새 기한, 연장한 사람과 시각을 조회할 수 있다.

데이터 모델, 응답 형식, 화면, 의존성, 설정은 바꾸지 않는다.

## 새 테스트

모두 이미 있는 HTTP 경로만 부른다. 그래서 고치기 전 코드에서도 그대로 돈다.

| 테스트 | 확인하는 것 | 고치기 전 |
|---|---|---|
| `test_history_of_someone_elses_loan_is_hidden` | 관계없는 직원이 연장된 남의 대여를 조회하면 404 "대여 내역을 찾을 수 없습니다"를 받는다(FR1.1, NFR1.1) | 실패. 200과 함께 기록을 받는다 |
| `test_history_does_not_reveal_which_loans_exist_or_were_extended` | 연장된 남의 대여, 연장된 적 없는 남의 대여, 없는 번호의 응답이 모두 같다(FR1.2) | 실패. 세 응답이 다르다 |
| `test_history_of_a_missing_loan_is_a_missing_loan` | 직원과 관리자가 없는 번호를 조회하면 404 "대여 내역을 찾을 수 없습니다"를 받는다(FR1.3). 매개변수로 2건 | 실패. 문구가 "연장 기록이 없습니다"다 |
| `test_manager_is_told_that_a_loan_was_never_extended` | 관리자가 연장된 적 없는 직원의 대여를 조회하면 404 "연장 기록이 없습니다"를 받는다(FR2.2) | 통과. 고치면서 이 응답이 바뀌지 않는지 지킨다 |

앞의 두 개가 재현 테스트다. 마지막 것은 비기능 요구사항 검토의 R-02가 빠졌다고 알려 준 경우다.

## Steps

팀 규칙에 따라 서버 테스트가 모두 HTTP 요청이라서, 업무 규칙과 API를 나누지 않고 함께 시험한다.

- [x] **Step 1. 테스트 실행 확인**: 코드를 바꾸기 전에 `unit-test-instructions.md`의 "시작하기 전에" 명령이 통과하는지 본다. 파일 구조와 설정은 바꿀 것이 없다.
- [x] **Step 2. 실패하는 테스트 쓰기(Red)**: 위 표의 테스트 4개를 쓰고 고치기 전 코드에서 돌린다. 앞의 세 개(4건)가 표에 적힌 이유로 실패하고 마지막 하나가 통과하는지 확인한다. 실패 메시지를 남겨 `code-summary.md`에 옮긴다. 다른 이유로 실패하면 멈추고 테스트부터 바로잡는다.
- [x] **Step 3. 고치기(Green)**: `services.py`와 `main.py`를 "바꾸는 것"대로 고치고 새 테스트가 모두 통과하는지 본다.
- [x] **Step 4. 다듬고 전체 확인(Refactor)**: 바뀐 코드가 주변의 모양과 맞는지 보고, 서버와 화면의 전체 테스트, `ruff`, `mypy`, 화면의 타입 검사를 돌린다. 하나라도 실패하면 `.sdlc/defects/VULN-0001.toml`의 `patch_attempts`를 1 올린다. 두 번 실패하면 멈추고 사람에게 알린다.
- [x] **Step 5. README 한 줄**: 14행을 위의 문장으로 바꾼다. 다른 줄은 그대로 둔다.

## 요구사항과 단계

이 작업에는 사용자 스토리가 없어 요구사항에 바로 잇는다.

| 요구사항 | 단계 |
|---|---|
| FR1.1, FR1.2, FR1.3 | 2, 3 |
| FR2.1, FR2.3 | 4(지금 있는 테스트) |
| FR2.2 | 2, 4 |
| FR3.1 | 5 |
| NFR1 | 2, 3 |
| NFR3 | 1, 4 |
| NFR2 | 다음 단계(Build and Test) |

## 여기서 하지 않는 것

- **검사 규칙(NFR2), 결함 기록의 마무리, 게이트**: 다음 단계인 Build and Test에서 한다. 고친 것을 모르는 쪽에게 다시 점검하게 하는 일도 그때 한다.
- **요구사항과 테스트 잇기**: 역시 다음 단계에서 한다. 새 테스트를 REQ-007(직원은 자기 대여만 본다)과 REQ-013(연장 기록 조회)에 잇는다. README 문장은 REQ-007을 연장 기록에도 분명히 적는 것뿐이라 REQ-013의 `revision`은 올리지 않는다.
- **커밋과 푸시**: 사람이 요청할 때 한다.

## Testing Contract

```json
{
  "version": 1,
  "methodology": "tdd",
  "source": "team",
  "ordering": "서버와 화면 모두, 요구사항마다 실패하는 테스트를 먼저 쓰고 그 테스트를 통과시키는 코드를 같은 변경에 넣는다.",
  "scope": "security-patch",
  "test_strategy": "minimal",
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
    "strategy": "minimal",
    "strategy_volume": [
      "One verifiable test per requirement at the narrowest effective level.",
      "At least one happy-path unit test per component.",
      "Unit tests are the default; a bugfix/security scope floor may require an integration or E2E regression when that is the narrowest level that reproduces the defect."
    ],
    "scope_floor": [
      "Include a targeted regression for the bug or vulnerability.",
      "Keep the existing test suite green."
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
  "input_sha256": "sha256:e08addb7af08d715f64410dade335f0d8b01f93937dbf105a700ddf9d82a1885",
  "contract_sha256": "sha256:e1f91e696ec6c16b2043c8ea564adb135b993f51337fc2c77e636a3541d3d5d8"
}
```
