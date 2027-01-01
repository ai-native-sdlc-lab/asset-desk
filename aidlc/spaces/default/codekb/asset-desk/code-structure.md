# Code Structure

## Repository Layout

```text
asset-desk/
├── README.md                 업무 규칙, 실행, 검사, 알려진 한계
├── .github/workflows/        병합 게이트 호출(PR마다)
├── .sdlc/                    합격 기준, 요구사항 목록, 요구사항-테스트 연결, 작업 항목, 결함 기록
├── backend/
│   ├── pyproject.toml        의존성과 도구 설정
│   ├── uv.lock               잠금 파일
│   ├── app/                  API 서버와 관리 명령
│   └── tests/                pytest
└── frontend/
    ├── index.html            진입 HTML
    ├── package.json          의존성과 스크립트
    ├── tsconfig.json         TypeScript 설정
    ├── vite.config.ts        개발 서버, 프록시, 테스트 환경
    └── src/                  React 화면과 테스트
```

AI-DLC가 설치한 폴더(`.claude/`, `aidlc/`)는 이 프로젝트의 코드가 아니므로 다루지 않는다.

## File Classification

### Backend (`backend/app/`, 806줄)

| 파일 | 줄 | 분류 | 내용 |
|---|---|---|---|
| `__init__.py` | 1 | Configuration | 패키지 설명 |
| `config.py` | 15 | Configuration | `DATABASE_URL`, 시간대, 업무 한도 상수 |
| `db.py` | 29 | Repository/DAO | 엔진, 세션 팩토리, 요청 단위 세션 |
| `main.py` | 175 | Controller/Handler | 라우트, 인증 의존성, 응답 변환, 오류 변환, 앱 생성 |
| `manage.py` | 40 | Controller/Handler | 사용자 등록 명령 |
| `models.py` | 122 | Model/Entity | 테이블 5개, `Role`, `LoanStatus`, `UtcDateTime` |
| `schemas.py` | 72 | Model/Entity | 요청과 응답 DTO |
| `security.py` | 34 | Utility/Helper | 비밀번호 해시, 세션 토큰 |
| `services.py` | 318 | Service/UseCase | 모든 업무 규칙과 DB 질의 |

### Backend Tests (`backend/tests/`, 969줄)

| 파일 | 줄 | 내용 |
|---|---|---|
| `conftest.py` | 79 | `Clock`, `client`, `login`, `manager`, `member`, `laptop` 픽스처 |
| `test_loans.py` | 139 | 대여 규칙 12개 |
| `test_extensions.py` | 654 | 기한 연장과 연장 기록 28개, 전에 만든 DB를 흉내 내는 도우미 |
| `test_auth.py` | 29 | 로그인과 세션 4개 |
| `test_items.py` | 34 | 비품 4개 |
| `test_users.py` | 34 | 사용자 등록 3개 |

### Frontend (`frontend/src/`, 934줄)

| 파일 | 줄 | 분류 | 내용 |
|---|---|---|---|
| `main.tsx` | 10 | Configuration | React 진입점 |
| `App.tsx` | 20 | Controller/Handler | 로그인 상태에 따라 화면 전환 |
| `LoginForm.tsx` | 47 | Controller/Handler | 로그인 폼 |
| `Dashboard.tsx` | 107 | Controller/Handler | 목록 상태, 서버 호출, 오류 표시 |
| `ItemForm.tsx` | 45 | Controller/Handler | 비품 등록 폼(관리자) |
| `RequestForm.tsx` | 71 | Controller/Handler | 대여 신청 폼, `seoulDate`, `MAX_LOAN_DAYS` |
| `LoanTable.tsx` | 161 | Controller/Handler | 대여 목록과 승인, 반려, 반납, 연장 |
| `api.ts` | 89 | Service/UseCase | API 타입과 호출 함수, `ApiError` |
| `styles.css` | 44 | Static/Asset | 전체 스타일 |
| `App.test.tsx` | 340 | Test | 화면 테스트 17개 |

Migration 파일과 Middleware 파일은 없다.

## Loan Code Map

대여와 반납 기한을 다루는 모든 자리다.

| 관심사 | 위치 |
|---|---|
| 저장 | `backend/app/models.py:91-108`, 기한 `:98`, 상태 `:99` |
| 연장 기록 저장 | `backend/app/models.py:111-122` |
| 상태 값 | `backend/app/models.py:17-21` |
| 한도 상수 | `backend/app/config.py:13-14` |
| 업무 날짜 계산 | `backend/app/services.py:52-53` |
| 신청과 기한 검사 | `backend/app/services.py:130-153`, 기한 검사 `:136-137` |
| 승인, 반려, 반납 | `backend/app/services.py:156-200` |
| 연장과 그 검사 | `backend/app/services.py:203-236, 278-289` |
| 연장 기록 조회 | `backend/app/services.py:239-247` |
| 연체 계산 | `backend/app/services.py:250-251` |
| 조회 범위(목록) | `backend/app/services.py:125-126` |
| 조회 권한, 처리 권한 | `backend/app/services.py:257-275` |
| 조건부 상태 변경 | `backend/app/services.py:292-310` |
| 요청과 응답 형식 | `backend/app/schemas.py:40-72` |
| HTTP 경로 | `backend/app/main.py:93-148` |
| 화면의 타입과 호출 | `frontend/src/api.ts:17-30, 74-89` |
| 기한 입력과 범위 | `frontend/src/RequestForm.tsx:10-17, 57-67` |
| 목록, 연체 표시, 버튼 | `frontend/src/LoanTable.tsx:48-90` |
| 연장 입력 | `frontend/src/LoanTable.tsx:77-87, 131-161` |
| 동작 연결 | `frontend/src/Dashboard.tsx:82-104` |
| 서버 테스트 | `backend/tests/test_loans.py`, `backend/tests/test_extensions.py` |
| 화면 테스트 | `frontend/src/App.test.tsx:66-340` |

## Code Patterns

### Backend

- **업무 규칙은 `services.py`에 모은다.** 함수는 `(db, actor, ..., now)` 순서로 받고 모델 객체를 돌려준다. 라우트는 한두 줄로 부르기만 한다(`main.py:104-121`).
- **대여 번호를 받는 함수는 `actor`로 대여를 찾는 것부터 한다.** `_get_visible_loan` 또는 그것을 부르는 `_get_loan_to_decide`가 첫 줄이다(`services.py:157, 180, 194, 204`). `get_extension(db, loan_id)`만 `actor`를 받지 않고 이 순서를 따르지 않는다(`services.py:239`).
- **라우트에서 쓰지 않는 사용자는 `_user`로 적는다.** 로그인만 요구한다는 뜻이다. `list_items`(`main.py:84`)와 `get_extension`(`main.py:125`)이 그렇다. 비품 목록은 모두에게 열린 자료이고 연장 기록은 그렇지 않다.
- **오류는 `DomainError`의 하위 클래스로 낸다.** `NotFound`, `Forbidden`, `Conflict`, `Invalid`가 있고(`services.py:28-45`) `ERROR_STATUS`가 상태 코드로 바꾼다(`main.py:29-34`). 정확한 클래스로 찾으므로(`main.py:159`) 표에 없는 하위 클래스는 `KeyError`가 된다.
- **메시지는 사용자에게 그대로 보이는 한국어 문장이다.** 화면은 `detail`이 문자열이면 그대로 보여 준다(`frontend/src/api.ts:55-62`).
- **상태 변경은 조건부 `UPDATE`다.** `_change_status` → 필요하면 `_update`로 재고 변경 → `_commit_and_refresh` 순서다(`services.py:292-310`). 세션이 `expire_on_commit=False`이고(`db.py:23`) 갱신이 객체와 동기화되지 않으므로(`services.py:303`), 다시 읽지 않으면 응답에 옛 값이 나간다.
- **현재 시각은 인자로 받는다.** 서비스 안에서 시계를 읽지 않는다.
- **내부 함수는 밑줄로 시작하고 파일 끝에 둔다.** 파일 안은 `# --- 대여 ---` 같은 구역 주석으로 나눈다.

### Frontend

- **상태는 `Dashboard`에 모은다.** 자식은 `onXxx` 콜백과 `busy`를 받고 서버를 직접 부르지 않는다.
- **모든 변경은 `run`을 거친다.** 동작을 실행하고 목록을 새로 읽으며, 401이면 로그아웃하고 다른 오류는 화면 위에 보여 준다(`Dashboard.tsx:20-42`).
- **행마다 입력이 필요하면 작은 컴포넌트가 입력 상태를 갖는다.** 반려 사유의 `Decision`과 새 기한의 `Extension`이 그 예다(`LoanTable.tsx:102-122, 131-161`).
- **입력 값은 문자열로 두고 보낼 때 바꾼다**(`RequestForm.tsx:20-26`).
- 라우터, 상태 관리 라이브러리, UI 라이브러리는 쓰지 않는다.

### Tests

- 서버 테스트는 실제 SQLite 파일과 HTTP 요청으로 확인한다. 가짜 객체는 시계뿐이다(`backend/tests/conftest.py:23-49`).
- 사용자는 `manager`, `manager2`, `member`, `other` 네 명이 미리 있다(`conftest.py:13-18`). 남의 대여를 시험할 때는 `login("other")`를 쓴다(`test_loans.py:126`, `test_extensions.py:397`).
- 남의 것과 없는 것이 같은 응답인지는 두 응답을 직접 비교해 확인한다(`test_extensions.py:393-406`).
- 시각은 서울 2026-03-10 09:00에서 시작하고 `clock.advance(...)`로 옮긴다. 8시간 넘게 옮기면 세션이 끝나므로 다시 로그인한다(`test_loans.py:49-54, 138-139`).
- 겹친 요청은 DB로 문장이 나가기 직전에 다른 요청을 끼워 넣어 만든다(`test_extensions.py:146-173`).
- 화면 테스트는 `fetch`를 대신하는 `stubApi`에 `"METHOD /경로"`별 응답을 적는다. 적지 않은 요청이 오면 실패한다(`App.test.tsx:25-35`).
- 이름은 확인하는 동작을 적는다. 화면 테스트의 이름은 한국어 문장이다.
- 테스트 이름은 `.sdlc/trace.toml`에서 참조하므로 이름을 바꾸면 그 파일도 어긋난다.
