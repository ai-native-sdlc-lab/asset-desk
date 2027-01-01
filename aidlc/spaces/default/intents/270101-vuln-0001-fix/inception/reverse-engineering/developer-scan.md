## Developer Code Scan Results

- 대상: asset-desk, 커밋 `b3f4477290795c01d0d583d65ca8d15cbed3797a`
- 범위: VULN-0001과 관련된 서버 코드(focused scan, Minimal)
- 소스를 읽기만 했다. 테스트, 빌드, 프로그램은 실행하지 않았다.

### Scan Coverage
- **Analyzed deeply**:
  - `backend/app/`
  - `backend/tests/`
  - `backend/pyproject.toml`
- **Skimmed only**:
  - `README.md`
  - `.sdlc/`
  - `backend/uv.lock`(이름과 버전, Python 버전 줄만)
  - `frontend/src/`(`api.ts`, `App.test.tsx`, `LoanTable.tsx`, `RequestForm.tsx`, `Dashboard.tsx`)
- **Left out**:
  - `backend/.venv/`
  - `backend/.mypy_cache/`, `backend/.pytest_cache/`, `backend/.ruff_cache/`
  - `backend/app/__pycache__/`, `backend/tests/__pycache__/`
  - `frontend/node_modules/`

기존 코드 지식 문서는 커밋 `6a90a51`을 읽고 만든 것이다. 그 뒤에 들어온 변경은 연장 기록 조회(REQ-013)와 Python 고정만이 아니다. 반납 기한 연장 기능 전체(REQ-009~REQ-012, 커밋 `d6452fc`)도 들어 있지 않다. 그래서 화면 파일도 바뀐 부분을 훑어 기존 문장과 줄 번호를 맞췄다. `.github/`, `.gitignore`, 나머지 `frontend/` 파일은 `6a90a51` 뒤로 바뀌지 않았다.

### Packages Found
- asset-desk-backend — API 서버와 관리 명령 — Python — 비품 대여 업무 규칙과 HTTP API
- asset-desk-frontend — 웹 화면(훑기만 함) — TypeScript — 서버 API를 부르는 React 화면

### Build System
- **Type**: uv(backend), npm(frontend)
- **Config Files**: `backend/pyproject.toml`, `backend/uv.lock`, `frontend/package.json`, `frontend/package-lock.json`
- **Build Dependencies**: 두 패키지 사이에 코드 의존은 없다. 화면이 HTTP로 서버를 부른다.

### APIs Discovered
- REST — `backend/app/main.py:66-132` — 경로 11개. 기존 문서보다 2개 늘었다: `POST /api/loans/{loan_id}/extend`(119-121줄), `GET /api/loans/{loan_id}/extension`(124-132줄)
- CLI — `backend/app/manage.py` — `create-user` 1개

번호를 받거나 남의 자료를 돌려줄 수 있는 경로의 검사:

| 경로 | 검사하는 곳 | 직원이 남의 대여를 지정하면 | 없는 번호면 |
|---|---|---|---|
| `GET /api/loans` | `services.py:125-126` | 목록에 나오지 않음 | 해당 없음 |
| `POST /api/loans/{loan_id}/approve`, `/reject` | `services.py:270-275` | 403(관리자가 아님) | 직원은 403, 관리자는 404 |
| `POST /api/loans/{loan_id}/return` | `services.py:194, 262-267` | 404 "대여 내역을 찾을 수 없습니다" | 같은 404 |
| `POST /api/loans/{loan_id}/extend` | `services.py:204, 262-267` | 404 "대여 내역을 찾을 수 없습니다" | 같은 404 |
| `GET /api/loans/{loan_id}/extension` | **없음** | 연장한 대여면 **200과 기록**, 아니면 404 "연장 기록이 없습니다" | 404 "연장 기록이 없습니다" |

`POST /api/loans`는 `item_id`를 받지만 비품은 로그인한 사람 모두가 보는 자료다. 같은 구멍이 있는 다른 경로는 없다.

### Frameworks & Libraries
- Python — `>=3.13,<3.14` — 커밋 `015234b`에서 `>=3.12`를 좁혔다
- fastapi 0.170.8, sqlalchemy 2.1.10, pydantic 2.14.4 등 잠금 버전은 기존 문서와 같다

### Test Coverage
- **Test Directories**: `backend/tests/`(함수 51개), `frontend/src/App.test.tsx`(17개)
- **Test Frameworks**: pytest, Vitest
- **Coverage Config**: 저장소의 도구 설정에는 없고 `.sdlc/policy.toml:28-31`에 기준이 있다
- 연장 기록 조회 테스트는 3개다(`test_extensions.py:621-654`). 빌린 사람, 관리자, 로그인하지 않은 사람, 연장한 적 없는 대여를 본다. **다른 직원이 조회하는 경우는 없다.**
- 연장에는 남의 대여와 없는 대여의 응답이 같은지 보는 테스트가 있다(`test_extensions.py:393-406`).

### Code Quality Indicators
- **Linting**: Ruff와 mypy strict, `backend/pyproject.toml:28-39`
- **CI/CD**: `.github/workflows/`의 게이트 호출 2개(기존 문서에서 가져옴, 이번에 열지 않음)
- **Documentation**: README에 업무 규칙이 있다. 코드 주석은 짧고 이유를 적는다

### Technical Debt Signals
- `GET /api/loans/{loan_id}/extension`에 대여 조회 권한 검사가 없다(`backend/app/main.py:124-132`, `backend/app/services.py:239-247`)
- `README.md:20`은 Python 3.12 이상이라고 적지만 `backend/pyproject.toml:5`는 3.13만 허용한다
- `README.md:14`는 연장 기록을 누가 조회하는지 적지 않는다. `README.md:15`는 직원이 자기 대여만 본다고 적는다
- 승인할 때 반납 기한이 지났는지 보지 않는다(`backend/app/services.py:156-176`)
- 30일 한도 검사가 신청과 연장에 따로 있다(`backend/app/services.py:136, 288`)

## Handoff Summary
- **Intent-relevant finding**: VULN-0001은 코드에서 확인된다. 라우트는 로그인한 사용자를 받지만 `_user`로 두고 쓰지 않는다(`backend/app/main.py:125-126`). `services.get_extension(db, loan_id)`는 요청한 사람을 받지 않고 `loan_id`만으로 기록을 찾는다(`backend/app/services.py:239-247`). 그래서 직원이 대여 번호를 바꿔 가며 남의 이전 기한, 새 기한, 연장한 사람의 `username`, 연장한 시각을 읽을 수 있다. 번호는 1부터 차례로 늘어나는 정수다.
- **Risks / follow-up**:
  - 대여 번호를 받는 다른 네 경로는 모두 `_get_visible_loan`을 거친다. 구멍은 이 경로 하나다.
  - `_get_visible_loan`의 404 문장("대여 내역을 찾을 수 없습니다")과 기록이 없을 때의 404 문장("연장 기록이 없습니다")이 다르다. 뒤의 문장은 `test_extensions.py:640-645`가 확인한다.
  - 화면은 이 경로를 부르지 않는다(`frontend/src/api.ts:64-89`).
  - `main.py`와 `services.py`는 `.sdlc/policy.toml:3-7`의 `sensitive_paths`다.
  - `.sdlc/trace.toml:84-88`의 REQ-013 연결에는 권한을 확인하는 테스트가 없다.
