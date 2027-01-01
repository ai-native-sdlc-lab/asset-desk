# Architecture

## Architecture Analysis

### System Overview

브라우저에서 도는 React SPA와 FastAPI 서버, 관계형 DB 하나로 된 작은 웹 앱이다. 화면은 `/api` 아래의 JSON API만 부르고, 모든 업무 규칙과 권한은 서버가 판단한다. 외부 시스템 연동, 메시지 큐, 예약 작업, 알림은 없다.

### Architectural Style

계층을 나눈 단일 서버(모놀리식) 구조다.

- 서버 프로세스 하나가 모든 API를 처리한다(`backend/app/main.py:162-175`).
- HTTP 계층(`main.py`), 업무 규칙(`services.py`), 데이터 모델(`models.py`)이 나뉜다. `services.py`는 HTTP를 알지 못하며 규칙 위반을 `DomainError`로 알린다(`backend/app/services.py:1, 28-45`).
- 저장소(repository) 계층은 따로 없다. `services.py`가 SQLAlchemy `Session`을 직접 쓴다.
- 권한을 한꺼번에 검사하는 계층은 없다. 서비스 함수가 저마다 검사 함수를 부른다. 부르지 않으면 막는 것이 없다(`services.py:239-247`이 그 예다).
- 화면은 별도 패키지다. 서버가 정적 파일을 제공하는 코드는 없고, 개발 서버의 프록시로만 이어진다(`frontend/vite.config.ts:6`).

### Component Relationships

```mermaid
flowchart TB
    subgraph Browser["브라우저 (frontend/src)"]
        AppC["App"] --> LoginForm
        AppC --> Dashboard
        Dashboard --> ItemForm
        Dashboard --> RequestForm
        Dashboard --> LoanTable
        LoanTable --> RequestForm
        LoginForm --> ApiTs["api.ts"]
        Dashboard --> ApiTs
    end
    subgraph Server["서버 (backend/app)"]
        Main["main.py<br/>HTTP API"] --> Schemas["schemas.py<br/>요청과 응답"]
        Main --> Services["services.py<br/>업무 규칙"]
        Main --> DbPy["db.py<br/>요청 단위 세션"]
        Services --> Models["models.py<br/>테이블"]
        Services --> Security["security.py<br/>해시와 토큰"]
        Services --> Config["config.py<br/>상수와 설정"]
        Schemas --> Config
        Schemas --> Models
        Manage["manage.py<br/>사용자 등록 명령"] --> Services
        Manage --> DbPy
    end
    ApiTs -->|"HTTP JSON /api"| Main
    Models --> Database[("SQLite<br/>또는 DATABASE_URL")]
    DbPy --> Database
```

텍스트 대안:

- `App`은 로그인 전에는 `LoginForm`, 뒤에는 `Dashboard`를 보여 준다. `Dashboard`는 `ItemForm`, `RequestForm`, `LoanTable`을 담는다. `LoanTable`은 `RequestForm`에서 기한 한도와 서울 날짜 함수를 가져다 쓴다. 서버 호출은 `LoginForm`과 `Dashboard`만 하며 모두 `api.ts`를 거친다.
- `main.py`는 `schemas.py`로 형식을 검사하고 `services.py`를 부른다. `services.py`는 `models.py`, `security.py`, `config.py`를 쓴다. `manage.py`는 HTTP 없이 `services.py`를 부른다.
- 세션은 `db.py`가 요청마다 하나씩 열고 닫는다.

순환 의존은 없다.

### Data Model

| 테이블 | 열 | 제약 |
|---|---|---|
| `users` | `id`, `username`, `password_hash`, `role` | `username` 유일, `role` CHECK |
| `login_sessions` | `token_hash`(PK), `user_id`, `expires_at` | `user_id` FK. 토큰 원문은 저장하지 않음 |
| `items` | `id`, `name`, `total_quantity`, `on_loan` | `name` 유일, `0 <= on_loan <= total_quantity` CHECK |
| `loans` | `id`, `item_id`, `borrower_id`, `quantity`, `due_date`, `status`, `requested_at`, `decided_by_id`, `decided_at`, `reject_reason`, `returned_at` | FK 3개, `borrower_id` 인덱스, `status` CHECK |
| `loan_extensions` | `id`, `loan_id`, `previous_due_date`, `new_due_date`, `extended_by_id`, `extended_at` | FK 2개, `loan_id` 유일 인덱스 |

정의는 `backend/app/models.py:55-122`에 있다. 대여에 대한 세부:

- `due_date`는 시각이 없는 `date`이고 비울 수 없다(`models.py:98`). 지금 기한만 담는다. 연장하면 이 값이 바뀌고 이전 기한은 `loan_extensions`에 남는다.
- `loan_extensions`는 대여 하나에 한 줄까지다. 유일성은 테이블 제약이 아니라 인덱스로 건다. 횟수를 바꿀 때 데이터를 옮기지 않고 지우기 위해서다(`models.py:115-116`).
- 연장 기록에는 빌린 사람이 없다. 누구의 대여인지는 `loan_id`로 `loans.borrower_id`를 봐야 안다.
- `status`는 문자열로 저장하고 허용 값을 CHECK 제약으로 묶는다(`models.py:41-48, 99`).
- 시각 열은 `UtcDateTime`으로 시간대가 있는 값만 받아 UTC로 저장한다(`models.py:24-38`).
- `decided_by_id`와 `decided_at`은 승인과 반려가 함께 쓴다(`models.py:101-102`). 반납한 사람은 남지 않고 `returned_at`만 남는다(`models.py:104`).

### Data Flow

1. 화면이 `Authorization: Bearer <token>`을 붙여 요청한다(`frontend/src/api.ts:41-53`).
2. `get_current_user`가 토큰의 해시로 세션을 찾고 만료를 확인한다(`main.py:57-61`, `services.py:87-91`).
3. Pydantic이 본문의 형식을, `services.py`가 업무 규칙과 권한을 검사한다.
4. 상태 변경은 조건을 붙인 `UPDATE` 한 문장으로 하고, 바뀐 행이 없으면 되돌린 뒤 `Conflict`를 낸다(`services.py:292-299`). 연장은 상태와 지금 기한을 함께 조건으로 쓴다(`services.py:207-220`).
5. 커밋한 뒤 대여를 다시 읽어(`services.py:307-310`) `_loan_read`가 응답으로 바꾼다. 이때 연체 여부를 계산한다(`main.py:135-148`).
6. 화면은 변경 요청이 끝날 때마다 비품과 대여 목록을 모두 새로 읽는다(`frontend/src/Dashboard.tsx:20-42`).

### Key Design Decisions

| 결정 | 근거 | 영향 |
|---|---|---|
| 현재 시각을 의존성으로 주입 | `main.py:37-43` | 테스트가 시각을 정할 수 있다. 서비스 함수는 `now`를 인자로 받는다 |
| 날짜 판단을 서울 시간으로 통일 | `config.py:9-10`, `services.py:52-53`, `frontend/src/RequestForm.tsx:13-17` | 서버 위치와 관계없이 같은 결과가 나온다. 같은 계산이 서버와 화면에 따로 있다 |
| 연체를 저장하지 않고 계산 | `services.py:250-251` | 예약 작업이 필요 없다. 기한이 바뀌면 연체 여부가 바로 바뀌고 과거의 연체는 남지 않는다 |
| 조건을 붙인 `UPDATE`로 동시 처리 방지 | `services.py:166-175, 207-220, 292-304` | 같은 대여를 동시에 처리하면 하나만 성공한다. 보유 수량도 넘지 않는다 |
| 연장 기록을 새 테이블에 저장 | `models.py:111-122` | 기존 테이블을 바꾸지 않아 전에 만든 DB에서도 동작한다(`test_extensions.py:236-265`가 확인) |
| 남의 대여는 404 | `services.py:262-267` | 대여가 있는지조차 알리지 않는다. 연장 기록 조회는 이 결정을 따르지 않는다 |
| 화면은 버튼만 감추고 권한은 서버가 검사 | `frontend/src/LoanTable.tsx:62` | 새 동작도 서버 검사가 필수다 |
| 토큰은 화면의 메모리에만 | `frontend/src/App.tsx:7-8` | 새로고침하면 다시 로그인한다 |

### Security Posture

- 비밀번호는 소금을 넣은 scrypt로 해시하고 상수 시간으로 비교한다(`backend/app/security.py:7-22`). 없는 계정도 같은 계산을 한다(`security.py:25-26`, `services.py:73`).
- 세션 토큰은 SHA-256 해시만 저장한다(`security.py:29-34`, `models.py:67-68`).
- 대여에 대한 권한은 두 함수가 판단한다. `_get_visible_loan`은 빌린 사람과 관리자만 통과시키고, `_get_loan_to_decide`는 거기에 관리자이면서 본인이 아닐 것을 더한다(`services.py:262-275`).
- `GET /api/loans/{loan_id}/extension`은 두 함수를 모두 거치지 않는다. 로그인한 직원이 남의 연장 기록을 읽을 수 있다(VULN-0001, CWE-639). 경로별 검사는 `api-documentation.md`의 Object Access Checks에 있다.
- 로그인 시도 횟수 제한은 없다(`README.md:46`).
- CORS, 보안 헤더, 요청 기록을 다루는 미들웨어는 없다. FastAPI의 기본 문서 경로를 끄는 설정도 없다(`main.py:171`).

### Improvement Opportunities

현재 구조에서 눈에 띄는 약한 곳이다. 무엇을 고칠지는 정하지 않는다.

- 권한 검사가 빠져도 알려 주는 장치가 없다. 연장 기록 조회의 구멍은 타입 검사와 기존 테스트에 걸리지 않는다.
- 스키마를 바꿀 방법이 없다. `create_all`은 없는 테이블만 만든다(`main.py:167`, `manage.py:28`).
- 업무 한도와 API 타입이 서버와 화면에 따로 적혀 있어 한쪽만 바뀔 수 있다.
- 로그와 감사 기록이 없다. 연장만 누가 언제 했는지 남는다.
- 대여 목록에 페이지 나누기나 필터가 없다(`services.py:119-127`).
- 승인 시점에 반납 기한이 이미 지났는지 보지 않는다(`services.py:156-176`).

### Observations for Loan Due-Date Extension

- 기존 DB 파일이 있는 환경에서는 저장 방식에 따라 결과가 다르다. 연장 기능은 첫 번째 방식을 썼다.
  - 새 테이블: `create_all`이 만든다.
  - `loans`의 새 열: 만들어지지 않아 `loans`를 읽는 질의가 실패한다.
  - 새 `LoanStatus` 값: 기존 테이블의 CHECK 제약이 거부한다.
- `_change_status`는 이름과 달리 어떤 열이든 바꿀 수 있지만 조건은 `status` 하나다(`services.py:292-299`). 상태가 그대로인 연장은 이 함수를 쓰지 않고, 지금 기한까지 조건에 넣은 `UPDATE`를 따로 쓴다.
- 기한을 검사하는 식은 신청(`services.py:136-137`)과 연장(`services.py:286-289`)에 따로 있다.

## Interaction Diagrams

아래 그림에서 `main`, `services`는 `backend/app/`의 모듈이다. 인증은 첫 그림에만 그렸으며 나머지 거래도 모두 거친다.

### 로그인과 요청 인증

```mermaid
sequenceDiagram
    actor User as 사용자
    participant UI as LoginForm / Dashboard
    participant API as main
    participant SVC as services
    participant DB as DB
    User->>UI: 이름과 비밀번호 입력
    UI->>API: POST /api/login
    API->>SVC: login(username, password, now)
    SVC->>DB: 사용자 조회, 비밀번호 확인
    alt 실패
        SVC-->>API: None
        API-->>UI: 401
    else 성공
        SVC->>DB: 만료된 세션 삭제, 새 세션 저장
        API-->>UI: token, username, role
    end
    UI->>API: 이후 요청에 Bearer token
    API->>SVC: find_user_by_token(token, now)
    SVC->>DB: 토큰 해시로 세션 조회
    alt 없거나 만료
        API-->>UI: 401, 로그인 화면으로 돌아감
    else 유효
        API->>SVC: 요청한 업무 처리
    end
```

텍스트 대안: 로그인에 성공하면 만료된 세션을 지우고 8시간짜리 새 세션을 만든다(`services.py:70-84`). 이후 요청은 토큰으로 사용자를 찾고, 없거나 만료되면 401을 받는다. 화면은 401을 받으면 로그인 화면으로 돌아간다(`Dashboard.tsx:34`).

### 대여 신청 (borrowing)

```mermaid
sequenceDiagram
    actor Borrower as 신청자
    participant Form as RequestForm
    participant Dash as Dashboard
    participant API as main
    participant SVC as services
    participant DB as DB
    Borrower->>Form: 비품, 수량, 반납 기한 입력
    Form->>Dash: onSubmit(itemId, quantity, dueDate)
    Dash->>API: POST /api/loans
    API->>API: LoanCreate 형식 검사
    API->>SVC: request_loan(actor, item_id, quantity, due_date, now)
    SVC->>SVC: 수량 1~5, 기한 오늘부터 30일 이내 검사
    SVC->>DB: 비품 조회
    alt 규칙 위반
        SVC-->>API: Invalid, NotFound, Conflict
        API-->>Dash: 422, 404, 409
    else 통과
        SVC->>DB: status=requested 대여 저장
        API-->>Dash: 201 LoanRead
    end
    Dash->>API: 성공하면 GET /api/items, GET /api/loans
```

텍스트 대안: 수량과 기한, 비품의 존재, 남은 수량을 차례로 검사하고 `requested` 대여를 저장한다(`services.py:130-153`). 재고는 줄지 않는다. 성공하면 폼을 비우고 두 목록을 새로 읽는다.

### 승인과 반려

```mermaid
sequenceDiagram
    actor Manager as 관리자
    participant Table as LoanTable
    participant API as main
    participant SVC as services
    participant DB as DB
    Manager->>Table: 승인 또는 반려
    Table->>API: POST /api/loans/ID/approve 또는 reject
    API->>SVC: approve_loan 또는 reject_loan
    SVC->>SVC: 관리자인지, 본인 신청이 아닌지 검사
    SVC->>DB: requested일 때만 상태 변경
    alt 이미 처리됨
        SVC->>DB: rollback
        API-->>Table: 409
    else 반려
        SVC->>DB: commit
        API-->>Table: 200 rejected, 사유 포함
    else 승인
        SVC->>DB: 남은 수량이 충분할 때만 on_loan 증가
        alt 재고 부족
            SVC->>DB: rollback
            API-->>Table: 409
        else 충분
            SVC->>DB: commit
            API-->>Table: 200 approved
        end
    end
```

텍스트 대안: 관리자가 아니거나 본인 신청이면 403이다. `requested`인 대여만 바꾸며 이미 처리되었으면 409다. 승인은 재고를 한 문장으로 확인하면서 줄이고, 부족하면 상태 변경까지 되돌린다(`services.py:156-190`). 승인할 때 반납 기한은 보지 않는다.

### 반납 (returning)

```mermaid
sequenceDiagram
    actor Returner as 빌린 사람 또는 관리자
    participant Table as LoanTable
    participant API as main
    participant SVC as services
    participant DB as DB
    Returner->>Table: 반납
    Table->>API: POST /api/loans/ID/return
    API->>SVC: return_loan(actor, loan_id, now)
    SVC->>DB: 대여 조회
    alt 없거나 볼 수 없는 대여
        API-->>Table: 404
    else 볼 수 있음
        SVC->>DB: approved일 때만 returned로 변경, returned_at 기록
        alt approved가 아님
            SVC->>DB: rollback
            API-->>Table: 409
        else 변경됨
            SVC->>DB: on_loan 감소, commit
            API-->>Table: 200 returned
        end
    end
```

텍스트 대안: 빌린 사람과 관리자만 대여를 찾을 수 있고 다른 직원은 404를 받는다. `approved`인 대여만 반납되며 재고가 돌아온다(`services.py:193-200`). 연체된 대여도 똑같이 반납된다.

### 반납 기한 연장 (extending)

```mermaid
sequenceDiagram
    actor Extender as 빌린 사람 또는 관리자
    participant Table as LoanTable
    participant API as main
    participant SVC as services
    participant DB as DB
    Extender->>Table: 새 반납 기한
    Table->>API: POST /api/loans/ID/extend (Dashboard를 거침)
    API->>SVC: extend_loan(actor, loan_id, due_date, now)
    SVC->>DB: 대여 조회(_get_visible_loan)
    alt 없거나 볼 수 없는 대여
        API-->>Table: 404
    else 연장할 수 없음
        API-->>Table: 409 또는 422와 이유
    else 통과
        SVC->>DB: approved이고 기한이 그대로일 때만 due_date 변경
        SVC->>DB: 연장 기록 저장, commit
        alt 그 사이 다른 요청이 먼저 끝남
            SVC->>DB: rollback
            API-->>Table: 다시 검사해 찾은 이유로 거절
        else 저장됨
            API-->>Table: 200 LoanRead, extended=true
        end
    end
```

텍스트 대안: 볼 수 있는 대여인지 먼저 확인하고 상태, 연체, 연장 여부, 새 기한을 차례로 검사한다. 기한 변경과 기록 저장은 한 번에 커밋한다. 겹친 요청은 조건부 `UPDATE`나 유일 인덱스에서 걸러진다(`services.py:203-236, 278-289`).

### 연장 기록 조회

```mermaid
sequenceDiagram
    actor Caller as 로그인한 사람 누구나
    participant API as main
    participant SVC as services
    participant DB as DB
    Caller->>API: GET /api/loans/ID/extension
    API->>API: 로그인 확인만 함
    API->>SVC: get_extension(loan_id), 요청한 사람을 넘기지 않음
    SVC->>DB: loan_id로 연장 기록 조회
    alt 기록 없음
        API-->>Caller: 404 연장 기록이 없습니다
    else 기록 있음
        API-->>Caller: 200 ExtensionRead
    end
```

텍스트 대안: 로그인만 확인하고 `loan_id`로 기록을 찾아 돌려준다(`main.py:124-132`, `services.py:239-247`). 반납이나 연장과 달리 누구의 대여인지 보지 않는다. 화면은 이 경로를 부르지 않는다.

### 대여 조회와 연체 표시

```mermaid
sequenceDiagram
    participant Dash as Dashboard
    participant API as main
    participant SVC as services
    participant DB as DB
    participant Table as LoanTable
    Dash->>API: GET /api/loans
    API->>SVC: list_loans(actor)
    SVC->>DB: 직원이면 자기 것만, 관리자면 전부
    loop 대여마다
        API->>SVC: is_overdue(loan, now)
        SVC-->>API: approved이고 due_date가 오늘보다 앞이면 참
    end
    API-->>Dash: LoanRead 목록
    Dash->>Table: loans
    Table->>Table: overdue면 연체, 아니면 상태 이름 표시
```

텍스트 대안: 조회 범위는 역할에 따라 다르다(`services.py:119-127`). 연체는 응답을 만들 때 계산한다(`main.py:144`). 화면은 `overdue`가 참이면 상태 대신 "연체"를 보여 준다(`LoanTable.tsx:58`).

### 비품 등록

```mermaid
sequenceDiagram
    actor Manager as 관리자
    participant Form as ItemForm
    participant API as main
    participant SVC as services
    participant DB as DB
    Manager->>Form: 이름과 보유 수량 입력
    Form->>API: POST /api/items (Dashboard를 거침)
    API->>SVC: create_item(actor, name, total_quantity)
    SVC->>SVC: 관리자인지, 수량이 1~1000인지 검사
    SVC->>DB: 저장
    alt 이름이 겹침
        SVC->>DB: rollback
        API-->>Form: 409
    else 저장됨
        API-->>Form: 201 ItemRead
    end
```

텍스트 대안: 관리자만 등록한다. 이름이 겹치면 DB의 유일 제약이 막고 409로 바뀐다(`services.py:106-113, 313-318`).
