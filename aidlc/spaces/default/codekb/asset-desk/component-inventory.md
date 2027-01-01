# Component Inventory

## Summary

| 묶음 | 컴포넌트 수 |
|---|---|
| Backend | 8 |
| Frontend | 7 |
| Tests | 2 |
| Delivery | 2 |

"대여 관련"은 반납 기한을 읽거나 쓰거나 보여 주는 코드가 있는지를 뜻한다.

## Backend Components

### Backend API
- **파일**: `backend/app/main.py`
- **책임**: 라우트 11개, 토큰 인증, 현재 시각 주입, 오류를 상태 코드로 변환, 모델을 응답으로 변환, 앱 생성과 테이블 생성
- **의존**: Backend Services, Backend Schemas, Backend Models, Backend Database, Backend Config, FastAPI
- **쓰는 곳**: Frontend API Client, Backend Tests
- **대여 관련**: 있음(93-148줄)

### Backend Services
- **파일**: `backend/app/services.py`
- **책임**: 모든 업무 규칙과 권한, DB 질의, 동시 처리 제어, 연체 계산
- **의존**: Backend Models, Backend Security, Backend Config, SQLAlchemy
- **쓰는 곳**: Backend API, Backend Manage CLI, Backend Tests
- **대여 관련**: 있음(116-310줄). 기한을 쓰는 곳은 신청(147줄)과 연장(215줄) 둘이다
- **권한 검사**: `_get_visible_loan`, `_get_loan_to_decide`, `_require_manager`(257-275줄). `get_extension`(239-247줄)은 어느 것도 부르지 않는다

### Backend Models
- **파일**: `backend/app/models.py`
- **책임**: `User`, `LoginSession`, `Item`, `Loan`, `LoanExtension` 테이블과 `Role`, `LoanStatus`, UTC 시각 타입
- **의존**: SQLAlchemy
- **쓰는 곳**: Backend Services, Backend API, Backend Schemas, Backend Manage CLI, Backend Tests
- **대여 관련**: 있음(17-21, 91-122줄)

### Backend Schemas
- **파일**: `backend/app/schemas.py`
- **책임**: 요청 검증과 응답 형식
- **의존**: Backend Models(열거형), Backend Config(한도), Pydantic
- **쓰는 곳**: Backend API
- **대여 관련**: 있음(40-72줄)

### Backend Config
- **파일**: `backend/app/config.py`
- **책임**: `DATABASE_URL`, 시간대, 세션 길이, 수량과 기간 한도
- **의존**: 표준 라이브러리
- **쓰는 곳**: Backend Services, Backend Schemas, Backend API, Backend Manage CLI
- **대여 관련**: 있음(10, 13-14줄)

### Backend Database
- **파일**: `backend/app/db.py`
- **책임**: 엔진 생성, SQLite 외래 키 켜기, 세션 팩토리, 요청 단위 세션
- **의존**: SQLAlchemy, FastAPI(`Request`)
- **쓰는 곳**: Backend API, Backend Manage CLI
- **대여 관련**: 없음

### Backend Security
- **파일**: `backend/app/security.py`
- **책임**: scrypt 비밀번호 해시, 세션 토큰 생성과 해시
- **의존**: 표준 라이브러리
- **쓰는 곳**: Backend Services, Backend Tests
- **대여 관련**: 없음

### Backend Manage CLI
- **파일**: `backend/app/manage.py`
- **책임**: 사용자 등록 명령, 테이블 생성
- **의존**: Backend Services, Backend Database, Backend Models, Backend Config
- **쓰는 곳**: 운영자(명령줄)
- **대여 관련**: 없음

## Frontend Components

### Frontend App
- **파일**: `frontend/src/App.tsx`, `frontend/src/main.tsx`, `frontend/index.html`, `frontend/src/styles.css`
- **책임**: 진입점, 세션 보관, 로그인 화면과 업무 화면 전환, 전체 스타일
- **의존**: Frontend LoginForm, Frontend Dashboard
- **대여 관련**: 없음

### Frontend LoginForm
- **파일**: `frontend/src/LoginForm.tsx`
- **책임**: 로그인 입력과 오류 표시
- **의존**: Frontend API Client
- **대여 관련**: 없음

### Frontend Dashboard
- **파일**: `frontend/src/Dashboard.tsx`
- **책임**: 비품과 대여 목록 상태, 서버 호출과 새로 읽기, 오류 표시, 로그아웃
- **의존**: Frontend API Client, Frontend ItemForm, Frontend RequestForm, Frontend LoanTable
- **대여 관련**: 있음(82-104줄)

### Frontend ItemForm
- **파일**: `frontend/src/ItemForm.tsx`
- **책임**: 비품 등록 입력(관리자에게만 보임)
- **의존**: React
- **대여 관련**: 없음

### Frontend RequestForm
- **파일**: `frontend/src/RequestForm.tsx`
- **책임**: 대여 신청 입력, 서울 날짜 계산 함수 `seoulDate`, 기한 한도 `MAX_LOAN_DAYS`
- **의존**: Frontend API Client(타입만)
- **쓰는 곳**: Frontend Dashboard, Frontend LoanTable(`seoulDate`, `MAX_LOAN_DAYS`), Frontend Tests(`seoulDate`)
- **대여 관련**: 있음(10-17, 57-67줄)

### Frontend LoanTable
- **파일**: `frontend/src/LoanTable.tsx`
- **책임**: 대여 목록, 연체와 연장 표시, 승인과 반려와 반납 버튼, 반려 사유 입력(`Decision`), 새 기한 입력(`Extension`)
- **의존**: Frontend API Client(타입만), Frontend RequestForm(`seoulDate`, `MAX_LOAN_DAYS`)
- **대여 관련**: 있음(전체)

### Frontend API Client
- **파일**: `frontend/src/api.ts`
- **책임**: API 타입, 호출 함수, 오류 변환(`ApiError`)
- **의존**: 브라우저 `fetch`
- **쓰는 곳**: Frontend LoginForm, Frontend Dashboard, 나머지 화면은 타입만
- **대여 관련**: 있음(2, 17-30, 74-89줄). 연장 기록 조회를 부르는 함수는 없다

## Test Components

### Backend Tests
- **파일**: `backend/tests/`
- **책임**: HTTP로 업무 규칙과 권한 확인, 시계 대체, 사용자 등록 확인, 전에 만든 DB와의 호환 확인
- **의존**: pytest, FastAPI `TestClient`, Backend API, Backend Services
- **대여 관련**: 있음(`test_loans.py`, `test_extensions.py`)

### Frontend Tests
- **파일**: `frontend/src/App.test.tsx`
- **책임**: 로그인, 역할별 버튼, 반려, 기한 연장, 오류와 만료, 서울 날짜 확인
- **의존**: Vitest, Testing Library, happy-dom
- **대여 관련**: 있음(66-340줄). 반납 버튼, 연체 표시, 신청 폼 제출은 확인하지 않는다

## Delivery Components

### SDLC Gate Policy
- **파일**: `.sdlc/policy.toml`, `.sdlc/requirements.toml`, `.sdlc/trace.toml`, `.sdlc/work/`, `.sdlc/defects/`
- **책임**: 합격 기준, 민감 경로, 요구사항 목록, 요구사항과 테스트의 연결, 작업 항목, 결함 기록
- **쓰는 곳**: CI Workflows가 부르는 외부 하네스
- **대여 관련**: 있음(`REQ-003`~`REQ-013`, `VULN-0001`)

### CI Workflows
- **파일**: `.github/workflows/gate-test.yml`, `.github/workflows/gate-judge.yml`
- **책임**: PR에서 외부 저장소 `ai-native-sdlc-lab/ai-native-sdlc`의 재사용 워크플로를 부름
- **의존**: 외부 저장소의 `main` 브랜치, 저장소 비밀값 `JUDGE_APP_KEY`(이름만 확인)
- **대여 관련**: 없음
