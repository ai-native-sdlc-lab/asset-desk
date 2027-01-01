# Developer Code Scan: asset-desk

- 의도: 직원이 빌린 비품의 반납 기한을 연장할 수 있게 해 주세요.
- 범위: 저장소 전체(`./`), 첫 스캔, 깊이 Standard
- 기준 커밋: `6a90a514927e27ae40a6ffde6b54fb464ee307d1`
- 방법: 소스를 읽기만 했다. 테스트, 빌드, 프로그램은 실행하지 않았으므로 통과 여부와 실제 커버리지 수치는 이 문서에 없다.

## Developer Code Scan Results

### Scan Coverage
- **Analyzed deeply**: 아래 파일은 처음부터 끝까지 읽었다.
  - `README.md`
  - `.gitignore` (AI-DLC 표시 구역 제외)
  - `.github/workflows/gate-test.yml`, `.github/workflows/gate-judge.yml`
  - `.sdlc/policy.toml`, `.sdlc/requirements.toml`, `.sdlc/trace.toml`, `.sdlc/work/WORK-0001.toml`, `.sdlc/work/WORK-0002.toml`
  - `backend/app/` (`__init__.py`, `config.py`, `db.py`, `main.py`, `manage.py`, `models.py`, `schemas.py`, `security.py`, `services.py`)
  - `backend/tests/` (`conftest.py`, `test_auth.py`, `test_items.py`, `test_loans.py`, `test_users.py`)
  - `backend/pyproject.toml`
  - `frontend/src/` (`App.tsx`, `Dashboard.tsx`, `ItemForm.tsx`, `LoanTable.tsx`, `LoginForm.tsx`, `RequestForm.tsx`, `api.ts`, `main.tsx`, `styles.css`, `App.test.tsx`)
  - `frontend/index.html`, `frontend/package.json`, `frontend/tsconfig.json`, `frontend/vite.config.ts`
- **Skimmed only**: 도구가 만든 잠금 파일이다. 직접 의존성의 버전과 의존 관계만 찾아 읽었다.
  - `backend/uv.lock`
  - `frontend/package-lock.json`
- **Left out**: 의존성 폴더와 도구 캐시라서 열지 않았다.
  - `backend/.venv/`
  - `backend/.mypy_cache/`, `backend/.pytest_cache/`, `backend/.ruff_cache/`
  - `backend/app/__pycache__/`, `backend/tests/__pycache__/`
  - `frontend/node_modules/`

### Packages Found
- `asset-desk-backend` 0.1.0 — API 서버와 관리 명령 — Python (>=3.12) — 사내 비품 대여 관리 API (`backend/pyproject.toml:1-10`)
- `asset-desk-frontend` 0.1.0 — 브라우저 SPA — TypeScript/React — 비품 대여 화면 (`frontend/package.json:1-27`)
- `.sdlc/`, `.github/workflows/` — 병합 게이트 설정 — TOML/YAML — 합격 기준, 요구사항 목록, 요구사항과 테스트의 연결

### Build System
- **Type**: backend는 uv(`package = false`, 배포 패키지를 만들지 않음), frontend는 npm + Vite
- **Config Files**: `backend/pyproject.toml`, `backend/uv.lock`, `frontend/package.json`, `frontend/package-lock.json`, `frontend/tsconfig.json`, `frontend/vite.config.ts`
- **Build Dependencies**: frontend → backend는 실행 시 HTTP(`/api`)로만 이어진다. 개발 서버가 `/api`를 `http://127.0.0.1:8000`으로 넘긴다(`frontend/vite.config.ts:6`). 두 패키지가 공유하는 코드나 생성된 타입은 없다.

### APIs Discovered
- REST(JSON) — `backend/app/main.py:64-114` — 엔드포인트 9개. 로그인 2, 비품 2, 대여 5
  - `POST /api/login` (67), `POST /api/logout` (76)
  - `GET /api/items` (81), `POST /api/items` (86)
  - `GET /api/loans` (91), `POST /api/loans` (96), `POST /api/loans/{loan_id}/approve` (102), `POST /api/loans/{loan_id}/reject` (107), `POST /api/loans/{loan_id}/return` (112)
- CLI — `backend/app/manage.py:17-36` — `create-user <username> [--role member|manager]`
- 기한을 바꾸는 엔드포인트는 없다. 반납 기한은 신청할 때 한 번 정해지고 그 뒤로 바꾸는 코드가 없다.

### Frameworks & Libraries
- 버전은 잠금 파일 기준이다.
- fastapi — 0.170.8 — HTTP API
- starlette — 1.11.2 — FastAPI의 기반(간접)
- pydantic — 2.14.4 — 요청과 응답 검증(간접, FastAPI를 통해 사용)
- sqlalchemy — 2.1.10 — ORM과 SQL
- uvicorn — 0.58.0 — ASGI 서버
- react, react-dom — 19.3.1 — 화면
- vite — 6.4.6 — 개발 서버와 번들
- typescript — 5.9.3 — 타입 검사
- pytest 9.2.0, httpx 0.29.0, coverage 7.18.1, mypy 2.5.0, ruff 0.17.8 — backend 개발 도구
- vitest 4.1.12, @vitest/coverage-v8 4.1.12, happy-dom 21.0.4, @testing-library/react 16.3.3, @testing-library/user-event 14.6.15 — frontend 테스트 도구

### Test Coverage
- **Test Directories**: `backend/tests/`, `frontend/src/App.test.tsx`
- **Test Frameworks**: pytest + FastAPI `TestClient`(httpx), Vitest + Testing Library + happy-dom
- **Test Count**: backend 함수 23개(`test_loans.py` 12, `test_auth.py` 4, `test_items.py` 4, `test_users.py` 3), frontend 7개
- **Coverage Config**: 저장소 안의 도구 설정에는 기준이 없다. 병합 게이트의 `.sdlc/policy.toml:27-30`에 변경 줄 80%, 변경 분기 70%, 최대 하락 1.0이 있다.

### Code Quality Indicators
- **Linting**: backend는 Ruff(`E, F, I, B, UP`, 줄 길이 100)와 mypy strict(`app`만), `backend/pyproject.toml:28-39`. frontend는 `tsc` strict만 있고 ESLint와 Prettier가 없다.
- **CI/CD**: `.github/workflows/gate-test.yml`이 PR마다, `gate-judge.yml`이 그 뒤에 외부 저장소의 재사용 워크플로를 부른다. 배포 파이프라인은 없다.
- **Documentation**: README에 업무 규칙, 실행법, 검사법, 알려진 한계가 있다. 코드 주석은 이유를 적는 짧은 한국어 주석이며 수가 적고 정확하다.

### Technical Debt Signals
- TODO, FIXME, `noqa`, `type: ignore`, `eslint-disable`, 건너뛴 테스트는 없다.
- 스키마 마이그레이션 도구가 없다. 시작할 때 `Base.metadata.create_all`만 부른다(`backend/app/main.py:148`, `backend/app/manage.py:28`). 이미 있는 테이블에는 열이나 제약을 더하지 못한다. README도 한계로 적었다(`README.md:45`).
- 업무 한도가 화면에 숫자로 중복되어 있다. 30일 `frontend/src/RequestForm.tsx:59`, 수량 5 `RequestForm.tsx:48`, 비품 1000 `frontend/src/ItemForm.tsx:36`. 원본은 `backend/app/config.py:13-15`다.
- API 타입이 `backend/app/schemas.py`와 `frontend/src/api.ts:1-28`에 손으로 두 번 적혀 있다.
- 승인할 때 반납 기한을 다시 보지 않는다(`backend/app/services.py:148-168`). 기한이 지난 신청도 승인되며 그 즉시 연체로 보인다.
- 기록(로그)을 남기는 코드가 없다. 대여의 변경 이력도 결정자와 결정 시각, 반납 시각만 남는다(`backend/app/models.py:101-104`).
- 로그인 시도 횟수를 제한하지 않는다(`README.md:44`).
- 관리자가 남의 대여를 반납 처리하는 경우를 확인하는 테스트가 없다. README 규칙(`README.md:12`)의 절반이 시험되지 않는다.
- `backend/tests/conftest.py:11`에 테스트 전용 고정 비밀번호가 있다. 운영 비밀값이 아니다. 비밀키나 개인정보는 발견하지 못했다.

## Handoff Summary
- **Intent-relevant finding**: 반납 기한은 `loans.due_date` 열 하나다(`backend/app/models.py:98`, NOT NULL `date`). 값은 `request_loan`에서만 쓰이며(`backend/app/services.py:135-142`), 그때 서울 날짜로 오늘부터 30일 이내인지 검사한다(`services.py:125-129`, `config.py:10,14`). 연체는 저장하지 않고 읽을 때마다 `status == approved`이고 `due_date < 오늘`인지로 계산한다(`services.py:195-196`). 그래서 `due_date`가 바뀌면 화면의 연체 표시도 따라 바뀐다. 연장 횟수, 원래 기한, 연장한 사람을 담을 자리는 지금 없다.
- **Risks / follow-up**:
  - 새 열이나 새 `LoanStatus` 값은 기존 DB 파일에 반영되지 않는다. 상태 열에는 허용 값을 적은 CHECK 제약이 있다(`models.py:41-48, 99`).
  - 상태를 바꾸는 공통 함수 `_change_status`는 `status`만 조건으로 비교한다(`services.py:223-230`). 상태가 그대로인 두 변경이 겹치면 둘 다 성공하고 나중 값이 남는다.
  - 30일 한도의 기준일은 신청일이다. 대여가 시작된 뒤의 한도는 README에도 코드에도 정해져 있지 않다.
  - 권한 선례가 두 가지다. 반납은 빌린 사람과 관리자가(`services.py:185-186, 207-212`), 승인과 반려는 본인이 아닌 관리자가(`services.py:215-220`) 한다. 연장이 어느 쪽을 따르는지는 정해져 있지 않다.
  - `DomainError`의 새 하위 클래스는 `ERROR_STATUS`에 등록하지 않으면 `KeyError`가 난다(`main.py:27-32, 138-140`).
  - 로그인은 8시간이면 끝난다. 시각을 하루 이상 앞으로 옮기는 테스트는 다시 로그인해야 한다(`backend/tests/test_loans.py:138-139`).
  - 대여 규칙은 README, `.sdlc/requirements.toml`, `.sdlc/trace.toml` 세 곳에 이어져 있다. `services.py`와 `main.py`는 정책의 `sensitive_paths`다(`.sdlc/policy.toml:3-7`).
