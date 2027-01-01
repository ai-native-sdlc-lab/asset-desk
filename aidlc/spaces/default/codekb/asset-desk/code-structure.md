# Code Structure

## Repository Layout

```text
asset-desk/
├── README.md                 업무 규칙, 실행, 검사, 알려진 한계
├── .github/workflows/        병합 게이트 호출(PR마다)
├── .sdlc/                    합격 기준, 요구사항 목록, 요구사항-테스트 연결, 작업 항목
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

### Backend (`backend/app/`, 691줄)

| 파일 | 줄 | 분류 | 내용 |
|---|---|---|---|
| `__init__.py` | 1 | Configuration | 패키지 설명 |
| `config.py` | 15 | Configuration | `DATABASE_URL`, 시간대, 업무 한도 상수 |
| `db.py` | 29 | Repository/DAO | 엔진, 세션 팩토리, 요청 단위 세션 |
| `main.py` | 156 | Controller/Handler | 라우트, 인증 의존성, 응답 변환, 오류 변환, 앱 생성 |
| `manage.py` | 40 | Controller/Handler | 사용자 등록 명령 |
| `models.py` | 107 | Model/Entity | 테이블 4개, `Role`, `LoanStatus`, `UtcDateTime` |
| `schemas.py` | 60 | Model/Entity | 요청과 응답 DTO |
| `security.py` | 34 | Utility/Helper | 비밀번호 해시, 세션 토큰 |
| `services.py` | 249 | Service/UseCase | 모든 업무 규칙과 DB 질의 |

### Backend Tests (`backend/tests/`, 315줄)

| 파일 | 줄 | 내용 |
|---|---|---|
| `conftest.py` | 79 | `Clock`, `client`, `login`, `manager`, `member`, `laptop` 픽스처 |
| `test_loans.py` | 139 | 대여 규칙 12개 |
| `test_auth.py` | 29 | 로그인과 세션 4개 |
| `test_items.py` | 34 | 비품 4개 |
| `test_users.py` | 34 | 사용자 등록 3개 |

### Frontend (`frontend/src/`, 645줄)

| 파일 | 줄 | 분류 | 내용 |
|---|---|---|---|
| `main.tsx` | 10 | Configuration | React 진입점 |
| `App.tsx` | 20 | Controller/Handler | 로그인 상태에 따라 화면 전환 |
| `LoginForm.tsx` | 47 | Controller/Handler | 로그인 폼 |
| `Dashboard.tsx` | 106 | Controller/Handler | 목록 상태, 서버 호출, 오류 표시 |
| `ItemForm.tsx` | 45 | Controller/Handler | 비품 등록 폼(관리자) |
| `RequestForm.tsx` | 68 | Controller/Handler | 대여 신청 폼, `seoulDate` |
| `LoanTable.tsx` | 96 | Controller/Handler | 대여 목록과 승인, 반려, 반납 버튼 |
| `api.ts` | 84 | Service/UseCase | API 타입과 호출 함수, `ApiError` |
| `styles.css` | 44 | Static/Asset | 전체 스타일 |
| `App.test.tsx` | 125 | Test | 화면 테스트 7개 |

Migration 파일과 Middleware 파일은 없다.

## Loan Code Map

대여와 반납 기한을 다루는 모든 자리다.

| 관심사 | 위치 |
|---|---|
| 저장 | `backend/app/models.py:91-107`, 기한 `:98`, 상태 `:99` |
| 상태 값 | `backend/app/models.py:17-21` |
| 한도 상수 | `backend/app/config.py:13-14` |
| 업무 날짜 계산 | `backend/app/services.py:48-49` |
| 신청과 기한 검사 | `backend/app/services.py:122-145`, 기한 검사 `:128-129` |
| 승인, 반려, 반납 | `backend/app/services.py:148-192` |
| 연체 계산 | `backend/app/services.py:195-196` |
| 조회 권한, 처리 권한 | `backend/app/services.py:207-220` |
| 조건부 상태 변경 | `backend/app/services.py:223-241` |
| 요청과 응답 형식 | `backend/app/schemas.py:40-60` |
| HTTP 경로 | `backend/app/main.py:91-129` |
| 화면의 타입과 호출 | `frontend/src/api.ts:17-28, 72-84` |
| 기한 입력과 범위 | `frontend/src/RequestForm.tsx:10-14, 54-64` |
| 목록, 연체 표시, 버튼 | `frontend/src/LoanTable.tsx:36-64` |
| 동작 연결 | `frontend/src/Dashboard.tsx:82-103` |
| 서버 테스트 | `backend/tests/test_loans.py` |
| 화면 테스트 | `frontend/src/App.test.tsx:63-125` |

## Code Patterns

### Backend

- **업무 규칙은 `services.py`에 모은다.** 함수는 `(db, actor, ..., now)` 순서로 받고 모델 객체를 돌려준다. 라우트는 한두 줄로 부르기만 한다(`main.py:102-114`).
- **오류는 `DomainError`의 하위 클래스로 낸다.** `NotFound`, `Forbidden`, `Conflict`, `Invalid`가 있고(`services.py:28-45`) `ERROR_STATUS`가 상태 코드로 바꾼다(`main.py:27-32`). 정확한 클래스로 찾으므로(`main.py:140`) 표에 없는 하위 클래스는 `KeyError`가 된다.
- **메시지는 사용자에게 그대로 보이는 한국어 문장이다.** 화면은 `detail`이 문자열이면 그대로 보여 준다(`frontend/src/api.ts:53-60`).
- **상태 변경은 조건부 `UPDATE`다.** `_change_status` → 필요하면 `_update`로 재고 변경 → `_commit_and_refresh` 순서다(`services.py:223-241`). 세션이 `expire_on_commit=False`이고(`db.py:23`) 갱신이 객체와 동기화되지 않으므로(`services.py:234`), 다시 읽지 않으면 응답에 옛 값이 나간다.
- **현재 시각은 인자로 받는다.** 서비스 안에서 시계를 읽지 않는다.
- **내부 함수는 밑줄로 시작하고 파일 끝에 둔다.** 파일 안은 `# --- 대여 ---` 같은 구역 주석으로 나눈다.

### Frontend

- **상태는 `Dashboard`에 모은다.** 자식은 `onXxx` 콜백과 `busy`를 받고 서버를 직접 부르지 않는다.
- **모든 변경은 `run`을 거친다.** 동작을 실행하고 목록을 새로 읽으며, 401이면 로그아웃하고 다른 오류는 화면 위에 보여 준다(`Dashboard.tsx:20-42`).
- **행마다 입력이 필요하면 작은 컴포넌트가 입력 상태를 갖는다.** 반려 사유의 `Decision`이 그 예다(`LoanTable.tsx:76-96`).
- **입력 값은 문자열로 두고 보낼 때 바꾼다**(`RequestForm.tsx:17-23`).
- 라우터, 상태 관리 라이브러리, UI 라이브러리는 쓰지 않는다.

### Tests

- 서버 테스트는 실제 SQLite 파일과 HTTP 요청으로 확인한다. 가짜 객체는 시계뿐이다(`backend/tests/conftest.py:23-49`).
- 시각은 서울 2026-03-10 09:00에서 시작하고 `clock.advance(...)`로 옮긴다. 8시간 넘게 옮기면 세션이 끝나므로 다시 로그인한다(`test_loans.py:49-54, 138-139`).
- 화면 테스트는 `fetch`를 대신하는 `stubApi`에 `"METHOD /경로"`별 응답을 적는다. 적지 않은 요청이 오면 실패한다(`App.test.tsx:23-33`).
- 이름은 확인하는 동작을 적는다. 화면 테스트의 이름은 한국어 문장이다.
- 테스트 이름은 `.sdlc/trace.toml`에서 참조하므로 이름을 바꾸면 그 파일도 어긋난다.
