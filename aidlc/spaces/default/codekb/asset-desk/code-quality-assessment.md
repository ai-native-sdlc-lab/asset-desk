# Code Quality Assessment

소스를 읽고 평가했다. 테스트, 린트, 타입 검사를 실행하지 않았으므로 통과 여부와 커버리지 수치는 확인하지 않았다.

## Summary

| 항목 | 평가 | 근거 |
|---|---|---|
| 이름 | good | 이름만으로 뜻이 드러난다 |
| 함수 크기 | good | `backend/app/`의 함수는 `extend_loan`(34줄)을 빼면 30줄 이하다. 화면의 `Dashboard`와 `LoanTable`은 대부분 JSX다 |
| 오류 처리 | good | 업무 오류를 한 곳에서 상태 코드로 바꾸고 화면까지 전한다 |
| 권한 검사 | fair | 대여를 다루는 경로 가운데 연장 기록 조회 하나가 검사를 거치지 않는다(VULN-0001) |
| 테스트 | good(서버), fair(화면) | 서버는 경계값과 동시성을 확인한다. 연장 기록 조회의 권한과 화면의 몇 가지 동작이 빠져 있다 |
| 중복 | fair | 한도와 타입이 서버와 화면에 따로 있다(`dependencies.md`) |
| 죽은 코드 | good | 찾지 못했다 |
| 운영 준비 | poor | 로그, 마이그레이션, 배포 설정이 없다 |

## Test Coverage

### Backend

함수 51개이며 모두 `backend/tests/`에 있다. 대여 테스트 12개가 확인하는 내용:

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

기한 연장 테스트 28개(`test_extensions.py`)는 파일 안의 구역대로 나뉜다.

| 구역 | 줄 | 개수 | 확인하는 것 |
|---|---|---|---|
| 데이터 모델과 전에 만든 DB | 233-277 | 3 | 연장 기능 전의 DB에서 새 테이블만 생기는지, 기록은 대여마다 하나인지 |
| 대여 조회 | 280-310 | 2 | 응답에 `extended`만 늘었는지, 목록의 질의 수가 그대로인지 |
| 연장과 권한 | 313-417 | 8 | 빌린 사람과 관리자의 연장, 남긴 기록, 로그인 필요, 남의 대여는 없는 대여와 같은 응답 |
| 제한과 거절 이유 | 420-511 | 7 | 기한의 경계, 한 번만, 상태, 연체, 거절 이유의 순서 |
| 겹친 요청과 저장 실패 | 514-611 | 5 | 동시에 연장하면 하나만 성공, 저장에 실패하면 기한도 그대로 |
| 연장 기록 조회 | 614-654 | 3 | 기록의 내용, 연장한 적 없으면 404, 로그인 필요 |

시험하지 않는 경우:

- **다른 직원이 연장 기록을 조회하는 경우**
- 없는 대여 번호로 연장 기록을 조회하는 경우
- 반납하면 연체 표시가 사라지는지
- 기한이 지난 신청을 승인하는 경우
- 없는 대여 번호로 승인, 반려, 반납하는 경우
- `manage.py`의 명령줄 처리

### Access Check Coverage

경로마다 어떤 검사를 하는지는 `api-documentation.md`의 Object Access Checks에 있다. 여기에는 그것을 확인하는 테스트만 적는다.

| 경로 | 남의 대여를 지정한 직원 | 관리자가 남의 대여를 다룸 | 로그인하지 않음 |
|---|---|---|---|
| `GET /api/loans` | `test_loans.py:128` | `test_loans.py:130` | `test_auth.py:14` |
| `POST .../approve` | `test_loans.py:65` | `test_loans.py:25` | 없음 |
| `POST .../reject` | 남의 것은 없음. 자기 신청을 반려하면 403인지만 확인(`test_loans.py:66-67`) | `test_loans.py:83-84` | 없음 |
| `POST .../return` | `test_loans.py:129` | 다른 것을 확인하면서 함께 거친다(`test_extensions.py:557-558`) | 없음 |
| `POST .../extend` | `test_extensions.py:393-406` | `test_extensions.py:341-347` | `test_extensions.py:372-382` |
| `GET .../extension` | **없음** | `test_extensions.py:621-637` | `test_extensions.py:648-654` |

로그인 검사는 모든 경로가 같은 의존성(`main.py:57-64`)을 쓴다. 남의 대여와 없는 대여의 응답이 같은지 직접 비교하는 테스트는 연장에만 있다.

### Frontend

`App.test.tsx`에 17개가 있다. 로그인 실패, 역할별 버튼, 남의 신청만 처리, 반려 사유, 서버 거절 메시지, 세션 만료, 서울 날짜를 7개가 확인하고, 기한 연장의 입력 범위와 표시, 거절, 연결 실패, 두 번 누르기를 10개가 확인한다.

시험하지 않는 경우: 신청 폼 제출, 반납 버튼, "연체" 표시, 비품 등록 제출, 로그아웃.

### Coverage Gates

저장소 안의 도구 설정에는 커버리지 기준이 없고 병합 게이트에만 있다(`.sdlc/policy.toml:28-31`): 변경한 줄 80%, 변경한 분기 70%, 전체 하락 1.0 이내.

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
- 병합에는 `quality-gate` 통과와 역할별 승인이 필요하다(`README.md:52`).
- 배포 단계는 없다.

`backend/app/main.py`, `services.py`, `security.py`는 `sensitive_paths`다(`.sdlc/policy.toml:3-7`). 대여 규칙과 API를 바꾸면 여기에 걸린다. `models.py`, `schemas.py`, `config.py`는 들어 있지 않다. 민감 경로에 어떤 절차가 더 붙는지는 외부 하네스에 있어 확인하지 않았다.

## Documentation Quality

- README의 업무 규칙은 아래 두 곳을 빼면 코드와 일치한다.
  - `README.md:15`는 직원이 자기 대여만 본다고 적지만, 연장 기록은 남의 것도 읽힌다.
  - `README.md:14`는 연장 기록을 조회할 수 있다고만 적고 누가 조회하는지 적지 않는다.
- `README.md:20`은 Python 3.12 이상이 필요하다고 적지만 `backend/pyproject.toml:5`는 3.13만 허용한다.
- 코드 주석은 짧고 "왜"를 적는다(예: `services.py:166, 264`, `security.py:25`).
- 설계 문서와 결정 기록은 코드 쪽에 없다. API 설명 문서도 따로 없다.

## Technical Debt

| 항목 | 위치 | 영향 |
|---|---|---|
| 연장 기록 조회에 권한 검사 없음 | `main.py:124-132`, `services.py:239-247` | 로그인한 직원이 남의 연장 기록을 읽는다(VULN-0001) |
| 마이그레이션 도구 없음 | `main.py:167`, `manage.py:28`, `README.md:47` | 기존 DB의 테이블을 바꿀 수 없다 |
| 한도와 타입의 중복 | `dependencies.md`의 표 | 한쪽만 바뀌면 화면과 서버가 어긋난다 |
| 30일 한도 검사가 두 곳 | `services.py:136, 288` | 신청과 연장의 한도를 함께 바꿔야 한다 |
| 승인할 때 기한을 보지 않음 | `services.py:156-176` | 승인 즉시 연체인 대여가 생길 수 있다 |
| 연장 말고는 변경 이력과 로그 없음 | `models.py:101-104` | 누가 반납 처리했는지 등을 알 수 없다 |
| 로그인 시도 제한 없음 | `README.md:46` | 비밀번호 대입을 막지 못한다 |
| 대여 목록에 페이지 나누기 없음 | `services.py:119-127` | 기록이 쌓이면 관리자 화면이 느려진다 |
| 새 `DomainError` 하위 클래스는 등록 필요 | `main.py:29-34, 159` | 빠뜨리면 500이 된다 |
| 외부 워크플로를 `main`으로 참조 | `.github/workflows/` | 이 저장소와 관계없이 게이트가 바뀐다 |

`backend/app/`과 `backend/tests/`에 TODO, FIXME, 린트 끄기, 건너뛴 테스트는 없다.

## Security and Privacy Findings

- 연장 기록 조회의 권한 검사 누락은 `.sdlc/defects/VULN-0001.toml`에 `confirmed`로 기록되어 있고, 코드를 읽어 같은 내용을 확인했다. 내용은 `api-documentation.md`의 Object Access Checks에 있다.
- 비밀키와 개인정보는 찾지 못했다.
- `backend/tests/conftest.py:11`에 테스트 전용 고정 비밀번호가 있다.
- `.env`와 `*.db`는 git에서 제외한다(`.gitignore`).

## Observations for Loan Due-Date Extension

- 남의 대여와 없는 대여의 응답을 비교하는 방법은 `test_extensions.py:393-406`에 선례가 있다.
- 연장 기록을 읽는 도우미 `read_history`가 이미 있다(`test_extensions.py:617-618`).
- `test_history_of_a_loan_never_extended_is_not_found`는 빌린 사람이 받는 404 문장 "연장 기록이 없습니다"까지 확인한다(`test_extensions.py:640-645`).
- 하루 넘게 시각을 옮기는 테스트는 다시 로그인해야 한다. 세션은 8시간이다(`test_loans.py:138-139`).
- 동시 처리를 확인하는 방법은 `test_loans.py:110-120`과 `test_extensions.py:517-535`에 선례가 있다.
- 화면 테스트에서 새 경로를 부르면 `stubApi`에 응답을 적어야 한다. 적지 않으면 "서버에 연결하지 못했습니다"로 보인다(`App.test.tsx:29`, `Dashboard.tsx:35`).
- 팀 규칙은 `.sdlc/policy.toml`과 `.github/`를 고치지 않는 것이다. 정책의 경로 목록에 없는 종류의 파일을 새로 만들 때는 사람에게 먼저 확인해야 할 수 있다. 정책의 경로 목록은 `.sdlc/policy.toml:3-26, 60-61, 77-78`에 있다.
