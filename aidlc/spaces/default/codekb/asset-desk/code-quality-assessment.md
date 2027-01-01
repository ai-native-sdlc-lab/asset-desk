# Code Quality Assessment

소스를 읽고 평가했다. 테스트, 린트, 타입 검사를 실행하지 않았으므로 통과 여부와 커버리지 수치는 확인하지 않았다.

## Summary

| 항목 | 평가 | 근거 |
|---|---|---|
| 이름 | good | 이름만으로 뜻이 드러난다 |
| 함수 크기 | good | `backend/app/`의 함수는 모두 30줄 이하다. 화면의 `Dashboard`와 `LoanTable`은 대부분 JSX다 |
| 오류 처리 | good | 업무 오류를 한 곳에서 상태 코드로 바꾸고 화면까지 전한다 |
| 테스트 | good(서버), fair(화면) | 서버는 경계값과 동시성을 확인한다. 화면은 몇 가지 동작이 빠져 있다 |
| 중복 | fair | 한도와 타입이 서버와 화면에 따로 있다(`dependencies.md`) |
| 죽은 코드 | good | 찾지 못했다 |
| 운영 준비 | poor | 로그, 마이그레이션, 배포 설정이 없다 |

## Test Coverage

### Backend

함수 23개이며 모두 `backend/tests/`에 있다. 대여 테스트 12개가 확인하는 내용:

| 테스트(`test_loans.py`) | 줄 | 확인하는 것 |
|---|---|---|
| `test_loan_from_request_to_return` | 15 | 신청부터 반납까지의 상태와 재고 |
| `test_request_boundaries` | 45 | 수량과 기한의 경계(오늘, +30일, 어제, +31일) |
| `test_today_follows_seoul_time` | 49 | 기한의 "오늘"이 서울 날짜인지 |
| `test_unknown_item` | 57 | 없는 비품은 404 |
| `test_member_cannot_approve_or_reject` | 61 | 직원의 승인과 반려는 403 |
| `test_manager_cannot_decide_own_request` | 70 | 관리자도 자기 신청은 403 |
| `test_reject_needs_reason_and_keeps_stock` | 78 | 사유 필수, 재고 그대로 |
| `test_decision_and_return_happen_only_once` | 88 | 두 번째 처리는 409 |
| `test_stock_is_checked_again_on_approval` | 100 | 승인할 때 재고를 다시 확인 |
| `test_concurrent_approvals_do_not_exceed_stock` | 110 | 동시에 승인해도 하나만 성공 |
| `test_member_sees_only_own_loans` | 123 | 조회 범위, 남의 대여 반납은 404 |
| `test_overdue_starts_the_day_after_due_date` | 133 | 기한 당일은 연체가 아니고 다음 날부터 연체 |

시험하지 않는 경우:

- 관리자가 남의 대여를 반납 처리하는 경우(`README.md:12`의 규칙)
- 반납하면 연체 표시가 사라지는지
- 기한이 지난 신청을 승인하는 경우
- 없는 대여 번호로 승인하거나 반려하는 경우
- `manage.py`의 명령줄 처리

### Frontend

`App.test.tsx`에 7개가 있다. 로그인 실패, 역할별 버튼, 남의 신청만 처리, 반려 사유, 서버 거절 메시지, 세션 만료, 서울 날짜를 확인한다.

시험하지 않는 경우: 신청 폼 제출, 반납 버튼, "연체" 표시, 비품 등록 제출, 로그아웃, 서버에 연결하지 못했을 때.

### Coverage Gates

저장소 안의 도구 설정에는 커버리지 기준이 없고 병합 게이트에만 있다(`.sdlc/policy.toml:27-30`): 변경한 줄 80%, 변경한 분기 70%, 전체 하락 1.0 이내.

## Linting and Static Analysis

| 대상 | 도구 | 범위 |
|---|---|---|
| backend | Ruff `E, F, I, B, UP`, 줄 길이 100 | 전체 |
| backend | mypy strict | `app`만. 테스트는 검사하지 않는다 |
| frontend | `tsc` strict | `src`, `vite.config.ts` |
| 전체 | Semgrep(게이트에서) | 보안 규칙 묶음 7개 |

화면에는 ESLint와 Prettier가 없다. 그래서 React 훅 규칙을 검사하지 않는다. `Dashboard.tsx:44-47`은 `run`을 의존성 배열에서 일부러 뺐고 이유를 주석으로 적었다. Ruff는 검사만 하고 형식 검사(`ruff format`)는 README와 게이트 어디에도 없다.

## CI/CD

- `gate-test.yml`: PR마다 외부 하네스의 테스트 워크플로를 읽기 권한으로 부른다.
- `gate-judge.yml`: 그 뒤에 판정 워크플로를 부른다.
- 병합에는 `quality-gate` 통과와 역할별 승인이 필요하다(`README.md:50`).
- 배포 단계는 없다.

`backend/app/main.py`, `services.py`, `security.py`는 `sensitive_paths`다(`.sdlc/policy.toml:3-7`). 대여 규칙과 API를 바꾸면 여기에 걸린다. `models.py`, `schemas.py`, `config.py`는 들어 있지 않다. 민감 경로에 어떤 절차가 더 붙는지는 외부 하네스에 있어 확인하지 않았다.

## Documentation Quality

- README의 업무 규칙은 코드와 일치한다.
- 코드 주석은 짧고 "왜"를 적는다(예: `services.py:158, 209`, `security.py:25`).
- 설계 문서와 결정 기록은 없다. API 설명 문서도 따로 없다.

## Technical Debt

| 항목 | 위치 | 영향 |
|---|---|---|
| 마이그레이션 도구 없음 | `main.py:148`, `manage.py:28`, `README.md:45` | 기존 DB의 테이블을 바꿀 수 없다 |
| 한도와 타입의 중복 | `dependencies.md`의 표 | 한쪽만 바뀌면 화면과 서버가 어긋난다 |
| 승인할 때 기한을 보지 않음 | `services.py:148-168` | 승인 즉시 연체인 대여가 생길 수 있다 |
| 변경 이력과 로그 없음 | `models.py:101-104` | 누가 반납 처리했는지 등을 알 수 없다 |
| 로그인 시도 제한 없음 | `README.md:44` | 비밀번호 대입을 막지 못한다 |
| 대여 목록에 페이지 나누기 없음 | `services.py:115-119` | 기록이 쌓이면 관리자 화면이 느려진다 |
| 새 `DomainError` 하위 클래스는 등록 필요 | `main.py:27-32, 140` | 빠뜨리면 500이 된다 |
| 외부 워크플로를 `main`으로 참조 | `.github/workflows/` | 이 저장소와 관계없이 게이트가 바뀐다 |

TODO, FIXME, 린트 끄기, 건너뛴 테스트는 없다.

## Security and Privacy Findings

- 비밀키와 개인정보는 찾지 못했다.
- `backend/tests/conftest.py:11`에 테스트 전용 고정 비밀번호가 있다.
- `.env`와 `*.db`는 git에서 제외한다(`.gitignore`).

## Observations for Loan Due-Date Extension

- 기한과 연체를 확인하는 기존 테스트(45, 49, 133줄)가 현재 동작의 기준이 된다.
- 하루 넘게 시각을 옮기는 테스트는 다시 로그인해야 한다. 세션은 8시간이다(`test_loans.py:138-139`).
- 동시 처리를 확인하는 방법은 `test_loans.py:110-120`에 선례가 있다.
- 화면 테스트에서 새 경로를 부르면 `stubApi`에 응답을 적어야 한다. 적지 않으면 "서버에 연결하지 못했습니다"로 보인다(`App.test.tsx:27`, `Dashboard.tsx:35`).
- 팀 규칙은 `.sdlc/policy.toml`과 `.github/`를 고치지 않는 것이다. 정책의 경로 목록에 없는 종류의 파일을 새로 만들 때는 사람에게 먼저 확인해야 할 수 있다. 정책의 경로 목록은 `.sdlc/policy.toml:3-25, 59-60, 76-77`에 있다.
