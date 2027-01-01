# API Documentation

## Overview

- 형식: REST, JSON, 접두사 `/api`(`backend/app/main.py:64`)
- 버전 표시는 없다.
- 인증: `Authorization: Bearer <token>`. `POST /api/login`만 인증 없이 부른다.
- 페이지 나누기, 필터, 정렬 인자, 호출 횟수 제한은 없다.
- 별도로 관리하는 OpenAPI 파일은 없다. FastAPI의 기본 문서 경로를 끄는 설정도 없다(`main.py:152`).

## Endpoints

| 메서드와 경로 | 권한 | 요청 본문 | 성공 | 위치 |
|---|---|---|---|---|
| `POST /api/login` | 없음 | `LoginRequest` | 200 `LoginResponse` | `main.py:67-73` |
| `POST /api/logout` | 토큰 | 없음 | 204 | `main.py:76-78` |
| `GET /api/items` | 로그인 | 없음 | 200 `ItemRead[]`, 이름순 | `main.py:81-83` |
| `POST /api/items` | 관리자 | `ItemCreate` | 201 `ItemRead` | `main.py:86-88` |
| `GET /api/loans` | 로그인. 직원은 자기 것만 | 없음 | 200 `LoanRead[]`, `id`순 | `main.py:91-93` |
| `POST /api/loans` | 로그인 | `LoanCreate` | 201 `LoanRead` | `main.py:96-99` |
| `POST /api/loans/{loan_id}/approve` | 본인이 아닌 관리자 | 없음 | 200 `LoanRead` | `main.py:102-104` |
| `POST /api/loans/{loan_id}/reject` | 본인이 아닌 관리자 | `LoanReject` | 200 `LoanRead` | `main.py:107-109` |
| `POST /api/loans/{loan_id}/return` | 빌린 사람, 관리자 | 없음 | 200 `LoanRead` | `main.py:112-114` |

`POST /api/logout`은 토큰이 있는지만 보고 유효한지는 확인하지 않는다. 대여 하나만 읽는 `GET /api/loans/{loan_id}`는 없다.

## Loan Contracts

### `LoanCreate` (`backend/app/schemas.py:40-43`)

| 필드 | 타입 | 형식 검사 | 업무 검사 |
|---|---|---|---|
| `item_id` | int | 필수 | 있는 비품인지(`services.py:130-132`) |
| `quantity` | int | 1~5 | 1~5를 다시 검사(`services.py:126-127`), 남은 수량 이내(`:133-134`) |
| `due_date` | date | 필수 | 서울 날짜로 오늘 이상, 오늘+30일 이하(`services.py:128-129`) |

### `LoanReject` (`backend/app/schemas.py:12, 46-47`)

`reason`은 앞뒤 공백을 떼고 1~200자다.

### `LoanRead` (`backend/app/schemas.py:50-60`)

| 필드 | 타입 | 설명 |
|---|---|---|
| `id`, `item_id`, `quantity` | int | |
| `item_name`, `borrower` | str | 비품 이름, 빌린 사람의 `username` |
| `due_date` | date | `YYYY-MM-DD` |
| `status` | `requested`, `approved`, `rejected`, `returned` | |
| `overdue` | bool | 응답할 때 계산(`main.py:126`) |
| `requested_at` | datetime | UTC |
| `reject_reason` | str 또는 null | |

결정한 사람과 시각(`decided_by_id`, `decided_at`), 반납 시각(`returned_at`)은 저장하지만 응답에 넣지 않는다.

## Error Contract

본문은 언제나 `{"detail": ...}`이다. 기계가 읽는 오류 코드와 요청 번호는 없다.

| 상태 | 원인 | `detail` |
|---|---|---|
| 401 | 토큰이 없거나 만료, 로그인 실패 | 문자열. `WWW-Authenticate: Bearer` 포함(`main.py:132-135`) |
| 403 | `Forbidden`. 관리자가 아님, 자기 신청을 처리 | 문자열 |
| 404 | `NotFound`. 없는 비품, 없거나 볼 수 없는 대여 | 문자열 |
| 409 | `Conflict`. 재고 부족, 이미 처리됨, 이름 중복 | 문자열 |
| 422 | `Invalid`. 업무 규칙의 범위 위반 | 문자열 |
| 422 | Pydantic 형식 오류 | 항목별 목록 |

422는 `detail`의 형태가 두 가지다. 화면은 문자열이면 그대로, 목록이면 "입력값을 확인해 주세요"를 보여 준다(`frontend/src/api.ts:53-60`).

대여 처리의 검사 순서:

- 승인과 반려: 관리자 여부(403) → 대여 존재(404) → 본인 신청 여부(403) → 상태(409) → 승인이면 재고(409)
- 반납: 존재와 조회 권한(404) → 상태(409)
- 신청: 수량(422) → 기한(422) → 비품 존재(404) → 재고(409)

## Internal Interfaces

### Service Functions (`backend/app/services.py`)

| 함수 | 줄 | 내는 오류 |
|---|---|---|
| `business_date(now) -> date` | 48 | |
| `create_user(db, username, password, role)` | 55 | `Invalid`, `Conflict` |
| `login(db, username, password, now)` | 66 | 실패하면 `None` |
| `find_user_by_token(db, token, now)` | 83 | 없으면 `None` |
| `logout(db, token)` | 90 | |
| `list_items(db)` | 98 | |
| `create_item(db, actor, name, total_quantity)` | 102 | `Forbidden`, `Invalid`, `Conflict` |
| `list_loans(db, actor)` | 115 | |
| `request_loan(db, actor, item_id, quantity, due_date, now)` | 122 | `Invalid`, `NotFound`, `Conflict` |
| `approve_loan(db, actor, loan_id, now)` | 148 | `Forbidden`, `NotFound`, `Conflict` |
| `reject_loan(db, actor, loan_id, reason, now)` | 171 | `Forbidden`, `NotFound`, `Conflict` |
| `return_loan(db, actor, loan_id, now)` | 185 | `NotFound`, `Conflict` |
| `is_overdue(loan, now) -> bool` | 195 | |

### Frontend API Client (`frontend/src/api.ts`)

`login`, `logout`, `listItems`, `createItem`, `listLoans`, `requestLoan`, `approveLoan`, `rejectLoan`, `returnLoan`이 위 엔드포인트와 하나씩 대응한다(62-84줄). 실패하면 `ApiError(status, message)`를 던진다. 응답을 실행 중에 검사하지 않고 타입만 붙인다(50줄).

### CLI

`python -m app.manage create-user <username> [--role member|manager]`. 비밀번호는 단말기에서 묻거나 표준 입력 첫 줄에서 읽는다. 규칙을 어기면 메시지를 표준 오류로 내고 1로 끝난다(`backend/app/manage.py:17-36`).

## Observations for Loan Due-Date Extension

- 대여에 대한 동작은 모두 `POST /api/loans/{loan_id}/<동사>` 모양이고 `LoanRead`를 돌려준다.
- `LoanRead`에 필드를 더하면 `frontend/src/api.ts:17-28`의 `Loan`과 `App.test.tsx:10-21`의 `LOAN`도 손으로 맞춰야 한다. 타입 검사는 서버와 화면의 차이를 알아내지 못한다.
- 한도(30일)를 알려 주는 API는 없다. 화면은 숫자를 직접 적어 쓴다.
