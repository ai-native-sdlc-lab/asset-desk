# API Documentation

## Overview

- 형식: REST, JSON, 접두사 `/api`(`backend/app/main.py:66`)
- 버전 표시는 없다.
- 인증: `Authorization: Bearer <token>`. `POST /api/login`만 인증 없이 부른다.
- 페이지 나누기, 필터, 정렬 인자, 호출 횟수 제한은 없다.
- 별도로 관리하는 OpenAPI 파일은 없다. FastAPI의 기본 문서 경로를 끄는 설정도 없다(`main.py:171`).

## Endpoints

| 메서드와 경로 | 권한 | 요청 본문 | 성공 | 위치 |
|---|---|---|---|---|
| `POST /api/login` | 없음 | `LoginRequest` | 200 `LoginResponse` | `main.py:69-75` |
| `POST /api/logout` | 토큰 | 없음 | 204 | `main.py:78-80` |
| `GET /api/items` | 로그인 | 없음 | 200 `ItemRead[]`, 이름순 | `main.py:83-85` |
| `POST /api/items` | 관리자 | `ItemCreate` | 201 `ItemRead` | `main.py:88-90` |
| `GET /api/loans` | 로그인. 직원은 자기 것만 | 없음 | 200 `LoanRead[]`, `id`순 | `main.py:93-95` |
| `POST /api/loans` | 로그인 | `LoanCreate` | 201 `LoanRead` | `main.py:98-101` |
| `POST /api/loans/{loan_id}/approve` | 본인이 아닌 관리자 | 없음 | 200 `LoanRead` | `main.py:104-106` |
| `POST /api/loans/{loan_id}/reject` | 본인이 아닌 관리자 | `LoanReject` | 200 `LoanRead` | `main.py:109-111` |
| `POST /api/loans/{loan_id}/return` | 빌린 사람, 관리자 | 없음 | 200 `LoanRead` | `main.py:114-116` |
| `POST /api/loans/{loan_id}/extend` | 빌린 사람, 관리자 | `LoanExtend` | 200 `LoanRead` | `main.py:119-121` |
| `GET /api/loans/{loan_id}/extension` | 로그인만 확인(VULN-0001) | 없음 | 200 `ExtensionRead` | `main.py:124-132` |

`POST /api/logout`은 토큰이 있는지만 보고 유효한지는 확인하지 않는다. 대여 하나만 읽는 `GET /api/loans/{loan_id}`는 없다.

## Object Access Checks

번호로 대상을 지정하거나 다른 사람의 자료를 돌려줄 수 있는 경로를 모두 적었다. 커밋 `b3f4477` 기준이다. 모두 로그인하지 않으면 401이다. 시험 여부는 `code-quality-assessment.md`의 Access Check Coverage에 있다.

| 경로 | 검사하는 곳 | 직원이 남의 대여를 지정 | 없는 번호 |
|---|---|---|---|
| `GET /api/loans` | `services.list_loans`의 `borrower_id` 조건(`services.py:125-126`) | 목록에 나오지 않음 | 해당 없음 |
| `POST /api/loans/{loan_id}/approve` | `_get_loan_to_decide`(`services.py:270-275`) | 403 "관리자만 할 수 있습니다" | 직원은 같은 403, 관리자는 404 |
| `POST /api/loans/{loan_id}/reject` | `_get_loan_to_decide`(`services.py:270-275`) | 403 "관리자만 할 수 있습니다" | 직원은 같은 403, 관리자는 404 |
| `POST /api/loans/{loan_id}/return` | `_get_visible_loan`(`services.py:262-267`) | 404 "대여 내역을 찾을 수 없습니다" | 같은 404 |
| `POST /api/loans/{loan_id}/extend` | `_get_visible_loan`(`services.py:262-267`) | 404 "대여 내역을 찾을 수 없습니다" | 같은 404 |
| `GET /api/loans/{loan_id}/extension` | 없음 | **연장한 대여면 200과 기록**, 연장하지 않았으면 404 "연장 기록이 없습니다" | 404 "연장 기록이 없습니다" |

관리자는 모든 대여를 볼 수 있으므로 표에서 직원의 경우만 적었다.

**연장 기록 조회에는 대여를 볼 수 있는지 확인하는 검사가 없다.** 결함 기록은 `.sdlc/defects/VULN-0001.toml`(CWE-639, high)이다.

- 라우트는 사용자를 `_user`로 받고 쓰지 않는다(`main.py:125-126`). `services.get_extension(db, loan_id)`는 누가 요청했는지 받지 않는다(`services.py:239-247`).
- 드러나는 것은 `ExtensionRead`의 네 항목이다. 이전 기한, 새 기한, 연장한 사람의 `username`, 연장한 시각이다. 200이 오면 그 번호의 대여가 있고 연장했다는 것도 알게 된다. 비품 이름과 수량은 나오지 않는다.
- 대여 번호는 차례로 늘어나는 정수라서 번호를 바꿔 가며 부를 수 있다.
- 화면은 이 경로를 부르지 않는다(`frontend/src/api.ts:64-89`). API를 직접 부를 때만 닿는다.

같은 구멍이 있는 다른 경로는 없다. `POST /api/loans`도 `item_id`를 받지만 비품은 로그인한 사람 모두가 `GET /api/items`로 보는 자료다.

## Loan Contracts

### `LoanCreate` (`backend/app/schemas.py:40-43`)

| 필드 | 타입 | 형식 검사 | 업무 검사 |
|---|---|---|---|
| `item_id` | int | 필수 | 있는 비품인지(`services.py:138-140`) |
| `quantity` | int | 1~5 | 1~5를 다시 검사(`services.py:134-135`), 남은 수량 이내(`:141-142`) |
| `due_date` | date | 필수 | 서울 날짜로 오늘 이상, 오늘+30일 이하(`services.py:136-137`) |

### `LoanReject` (`backend/app/schemas.py:12, 46-47`)

`reason`은 앞뒤 공백을 떼고 1~200자다.

### `LoanExtend` (`backend/app/schemas.py:50-51`)

`due_date`(date, 필수)는 새 반납 기한이다. 지금 기한보다 늦고 서울 날짜로 오늘+30일 이하여야 한다(`services.py:286-289`).

### `LoanRead` (`backend/app/schemas.py:61-72`)

| 필드 | 타입 | 설명 |
|---|---|---|
| `id`, `item_id`, `quantity` | int | |
| `item_name`, `borrower` | str | 비품 이름, 빌린 사람의 `username` |
| `due_date` | date | `YYYY-MM-DD` |
| `status` | `requested`, `approved`, `rejected`, `returned` | |
| `overdue` | bool | 응답할 때 계산(`main.py:144`) |
| `extended` | bool | 연장 기록이 있는지(`main.py:145`) |
| `requested_at` | datetime | UTC |
| `reject_reason` | str 또는 null | |

결정한 사람과 시각(`decided_by_id`, `decided_at`), 반납 시각(`returned_at`)은 저장하지만 응답에 넣지 않는다.

### `ExtensionRead` (`backend/app/schemas.py:54-58`)

| 필드 | 타입 | 설명 |
|---|---|---|
| `previous_due_date`, `new_due_date` | date | 연장하기 전과 뒤의 기한 |
| `extended_by` | str | 연장한 사람의 `username`. 빌린 사람이나 관리자다 |
| `extended_at` | datetime | UTC |

## Error Contract

본문은 언제나 `{"detail": ...}`이다. 기계가 읽는 오류 코드와 요청 번호는 없다.

| 상태 | 원인 | `detail` |
|---|---|---|
| 401 | 토큰이 없거나 만료, 로그인 실패 | 문자열. `WWW-Authenticate: Bearer` 포함(`main.py:151-154`) |
| 403 | `Forbidden`. 관리자가 아님, 자기 신청을 처리 | 문자열 |
| 404 | `NotFound`. 없는 비품, 없거나 볼 수 없는 대여, 연장 기록 없음 | 문자열 |
| 409 | `Conflict`. 재고 부족, 이미 처리됨, 이름 중복, 연장할 수 없는 상태, 연체, 이미 연장함 | 문자열 |
| 422 | `Invalid`. 업무 규칙의 범위 위반 | 문자열 |
| 422 | Pydantic 형식 오류 | 항목별 목록 |

422는 `detail`의 형태가 두 가지다. 화면은 문자열이면 그대로, 목록이면 "입력값을 확인해 주세요"를 보여 준다(`frontend/src/api.ts:55-62`).

대여 처리의 검사 순서:

- 승인과 반려: 관리자 여부(403) → 대여 존재(404) → 본인 신청 여부(403) → 상태(409) → 승인이면 재고(409)
- 반납: 존재와 조회 권한(404) → 상태(409)
- 연장: 존재와 조회 권한(404) → 상태(409) → 연체(409) → 이미 연장함(409) → 지금 기한보다 늦은지(422) → 30일 이내인지(422)
- 연장 기록 조회: 기록 존재(404). 조회 권한은 보지 않는다
- 신청: 수량(422) → 기한(422) → 비품 존재(404) → 재고(409)

본문의 형식 오류(422)는 위 순서보다 먼저 걸린다. 그래서 남의 대여든 없는 대여든 같은 422가 나온다(`test_extensions.py:385-406`).

## Internal Interfaces

### Service Functions (`backend/app/services.py`)

| 함수 | 줄 | 내는 오류 |
|---|---|---|
| `business_date(now) -> date` | 52 | |
| `create_user(db, username, password, role)` | 59 | `Invalid`, `Conflict` |
| `login(db, username, password, now)` | 70 | 실패하면 `None` |
| `find_user_by_token(db, token, now)` | 87 | 없으면 `None` |
| `logout(db, token)` | 94 | |
| `list_items(db)` | 102 | |
| `create_item(db, actor, name, total_quantity)` | 106 | `Forbidden`, `Invalid`, `Conflict` |
| `list_loans(db, actor)` | 119 | |
| `request_loan(db, actor, item_id, quantity, due_date, now)` | 130 | `Invalid`, `NotFound`, `Conflict` |
| `approve_loan(db, actor, loan_id, now)` | 156 | `Forbidden`, `NotFound`, `Conflict` |
| `reject_loan(db, actor, loan_id, reason, now)` | 179 | `Forbidden`, `NotFound`, `Conflict` |
| `return_loan(db, actor, loan_id, now)` | 193 | `NotFound`, `Conflict` |
| `extend_loan(db, actor, loan_id, due_date, now)` | 203 | `NotFound`, `Conflict`, `Invalid` |
| `get_extension(db, loan_id)` | 239 | `NotFound`. `actor`를 받지 않는다 |
| `is_overdue(loan, now) -> bool` | 250 | |

### Frontend API Client (`frontend/src/api.ts`)

`login`, `logout`, `listItems`, `createItem`, `listLoans`, `requestLoan`, `approveLoan`, `rejectLoan`, `returnLoan`, `extendLoan`이 위 엔드포인트와 하나씩 대응한다(64-89줄). 연장 기록 조회에 대응하는 함수는 없다. 실패하면 `ApiError(status, message)`를 던진다. 응답을 실행 중에 검사하지 않고 타입만 붙인다(52줄).

### CLI

`python -m app.manage create-user <username> [--role member|manager]`. 비밀번호는 단말기에서 묻거나 표준 입력 첫 줄에서 읽는다. 규칙을 어기면 메시지를 표준 오류로 내고 1로 끝난다(`backend/app/manage.py:17-36`).

## Observations for Loan Due-Date Extension

- 대여를 바꾸는 동작은 모두 `POST /api/loans/{loan_id}/<동사>` 모양이고 `LoanRead`를 돌려준다. 연장 기록 조회만 `GET`이고 `ExtensionRead`를 돌려준다.
- `LoanRead`에 필드를 더하면 `frontend/src/api.ts:17-30`의 `Loan`과 `App.test.tsx:12-23`의 `LOAN`도 손으로 맞춰야 한다. 타입 검사는 서버와 화면의 차이를 알아내지 못한다. 화면의 `extended`는 일부러 선택 항목으로 두었다(`api.ts:26-27`).
- 한도(30일)를 알려 주는 API는 없다. 화면은 숫자를 직접 적어 쓴다.
