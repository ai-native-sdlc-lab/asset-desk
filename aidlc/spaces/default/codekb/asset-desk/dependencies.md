# Dependencies

버전 표는 `technology-stack.md`에 있다. 이 문서는 무엇이 무엇에 기대는지를 다룬다.

## Internal Dependencies

### Between Packages

```mermaid
flowchart LR
    FE["asset-desk-frontend"] -->|"HTTP /api"| BE["asset-desk-backend"]
    BE --> DB[("DB")]
    CI["CI Workflows"] --> Gate["외부 하네스<br/>ai-native-sdlc-lab/ai-native-sdlc"]
    Gate -->|"기준과 연결을 읽음"| SDLC[".sdlc/"]
    Gate -->|"검사와 테스트 실행"| BE
    Gate -->|"검사와 테스트 실행"| FE
```

텍스트 대안: 화면은 HTTP로만 서버에 기대고 서버는 DB에 기댄다. CI는 외부 하네스를 부르고, 하네스는 `.sdlc/`의 기준에 따라 두 패키지의 검사와 테스트를 실행한다. 하네스의 동작은 이 저장소 밖에 있어 확인하지 않았으며, 화살표는 `.sdlc/policy.toml`의 내용에서 읽은 것이다.

두 패키지가 공유하는 코드는 없다. 대신 아래 내용이 양쪽에 따로 적혀 있어 함께 바꿔야 한다.

| 내용 | 서버 | 화면 |
|---|---|---|
| 응답 타입 | `backend/app/schemas.py:20-72` | `frontend/src/api.ts:4-30`(`ExtensionRead`는 없음) |
| 역할과 대여 상태 | `backend/app/models.py:12-21` | `frontend/src/api.ts:1-2` |
| 기한 한도 30일 | `backend/app/config.py:14` | `frontend/src/RequestForm.tsx:11` |
| 대여 수량 한도 5 | `backend/app/config.py:13` | `frontend/src/RequestForm.tsx:51` |
| 비품 수량 한도 1000 | `backend/app/config.py:15` | `frontend/src/ItemForm.tsx:36` |
| 사유 200자 | `backend/app/schemas.py:12`, `models.py:103` | `frontend/src/LoanTable.tsx:113` |
| 서울 날짜 | `backend/app/services.py:52-53` | `frontend/src/RequestForm.tsx:13-17` |
| 연장할 수 있는 조건 | `backend/app/services.py:278-289` | `frontend/src/LoanTable.tsx:77-80` |

### Backend Modules

| 모듈 | 의존하는 모듈 |
|---|---|
| `main` | `services`, `schemas`, `models`, `db`, `config` |
| `services` | `models`, `security`, `config` |
| `schemas` | `models`, `config` |
| `manage` | `services`, `db`, `models`, `config` |
| `models`, `db`, `security`, `config` | 없음 |

### Frontend Modules

| 모듈 | 의존하는 모듈 |
|---|---|
| `main.tsx` | `App`, `styles.css` |
| `App` | `LoginForm`, `Dashboard`, `api`(타입) |
| `Dashboard` | `api`, `ItemForm`, `RequestForm`, `LoanTable` |
| `LoginForm` | `api` |
| `LoanTable` | `api`(타입), `RequestForm`(`MAX_LOAN_DAYS`, `seoulDate`) |
| `RequestForm` | `api`(타입) |
| `ItemForm`, `api` | 없음 |

순환 의존은 없다.

### Documentation and Trace Links

업무 규칙은 README 문장 → `.sdlc/requirements.toml`의 `REQ-*` → `.sdlc/trace.toml`의 테스트 이름으로 이어진다.

- `requirements.toml`의 `source`는 `REQ-001`~`REQ-008`과 `REQ-013`이 `README.md#업무-규칙`을 가리킨다. 이 제목이 바뀌면 아홉 항목의 연결이 모두 끊긴다. `REQ-009`~`REQ-012`는 `aidlc/` 아래의 요구사항 문서를 가리킨다.
- 원문의 뜻이 바뀌면 `revision`을 올린다는 규칙이 있다(`requirements.toml:1`). 아직 `revision`을 적은 항목은 없다.
- `trace.toml`은 `묶음::클래스::이름`으로 테스트를 적고 매개변수는 적지 않는다(`trace.toml:1`).
- `REQ-013`에 이어진 테스트 셋 가운데 다른 직원의 조회를 확인하는 것은 없다(`trace.toml:84-88`).

## External Dependencies

### Runtime

| 패키지 | 직접 의존성 |
|---|---|
| backend | fastapi, sqlalchemy, uvicorn |
| frontend | react, react-dom |

backend의 주요 간접 의존성은 pydantic, starlette, anyio, h11, opentelemetry-api(FastAPI가 끌어옴)다. `app/schemas.py`는 pydantic을 직접 가져다 쓰지만 `pyproject.toml`에는 선언하지 않았다.

### Version Constraints

- backend의 패키지는 하한만 적는다(`>=`). 실제 버전은 `uv.lock`이 정하고 게이트는 `uv sync --locked`로 설치한다(`.sdlc/policy.toml:48`).
- Python은 상한까지 적어 3.13만 허용한다(`backend/pyproject.toml:5`).
- frontend는 `^` 범위를 적고 `npm ci`로 잠금 파일대로 설치한다(`.sdlc/policy.toml:66`).
- 잠금 파일에서 서로 어긋나는 버전 요구는 찾지 못했다. 보안 권고 조회는 하지 않았다.

### External Services

- 실행 중에 부르는 외부 서비스는 없다.
- CI는 외부 저장소의 재사용 워크플로를 `main` 브랜치로 부른다(`.github/workflows/gate-test.yml:10`, `gate-judge.yml:12`). 고정된 버전이 아니므로 그쪽이 바뀌면 이 저장소의 게이트도 바뀐다.
