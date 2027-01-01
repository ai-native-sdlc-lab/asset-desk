# Technology Stack

"선언"은 `pyproject.toml`이나 `package.json`에 적힌 범위이고, "잠금"은 잠금 파일에 적힌 실제 버전이다.

## Languages and Runtimes

| 언어 | 버전 | 쓰는 곳 | 근거 |
|---|---|---|---|
| Python | 3.13만(`>=3.13,<3.14`) | `backend/` | `backend/pyproject.toml:5`, `backend/uv.lock:3` |
| TypeScript | 선언 `^5.6.0`, 잠금 5.9.3 | `frontend/` | `frontend/package.json:24` |
| Node.js | 20 이상 | frontend 도구 | `README.md:20`. `package.json`에는 적혀 있지 않다 |
| CSS, HTML | | `frontend/` | `frontend/src/styles.css`, `frontend/index.html` |

Python은 개발 PC와 CI에서 커버리지가 세는 줄이 달라 3.13으로 고정했다(커밋 `015234b`). `README.md:20`에는 아직 3.12 이상이라고 적혀 있다.

TypeScript는 `strict`, `noUncheckedIndexedAccess`, `noUnusedLocals`, `noUnusedParameters`를 켜고 대상은 ES2022다(`frontend/tsconfig.json`).

## Backend

| 이름 | 선언 | 잠금 | 용도 |
|---|---|---|---|
| fastapi | `>=0.115` | 0.170.8 | HTTP API, 의존성 주입 |
| sqlalchemy | `>=2.0` | 2.1.10 | ORM(타입이 있는 선언형), SQL |
| uvicorn | `>=0.30` | 0.58.0 | ASGI 서버 |
| pydantic | 선언 없음(FastAPI를 통해) | 2.14.4 | 요청과 응답 검증 |
| starlette | 선언 없음(FastAPI를 통해) | 1.11.2 | FastAPI의 기반 |

비밀번호 해시(`hashlib.scrypt`), 토큰(`secrets`), 시간대(`zoneinfo`), 명령줄(`argparse`)은 표준 라이브러리를 쓴다.

## Frontend

| 이름 | 선언 | 잠금 | 용도 |
|---|---|---|---|
| react, react-dom | `^19.0.0` | 19.3.1 | 화면 |
| vite | `^6.0.0` | 6.4.6 | 개발 서버, 번들 |
| @vitejs/plugin-react | `^4.3.0` | 4.7.0 | React 변환 |

실행 시 의존성은 `react`와 `react-dom`뿐이다.

## Data Store

- 기본은 SQLite 파일 `backend/asset_desk.db`다(서버를 `backend/`에서 실행할 때). `DATABASE_URL` 환경 변수로 바꾼다(`backend/app/config.py:7`).
- SQLite에서만 시험했다(`README.md:48`). 다른 DB의 드라이버는 의존성에 없다.
- 마이그레이션 도구는 없다.

## Development and Test Tools

| 이름 | 선언 | 잠금 | 용도 |
|---|---|---|---|
| uv | | | Python 환경과 잠금 |
| npm | | | frontend 패키지 |
| ruff | `>=0.6` | 0.17.8 | 린트(`E, F, I, B, UP`) |
| mypy | `>=1.11` | 2.5.0 | 타입 검사(strict, `app`만) |
| pytest | `>=8.0` | 9.2.0 | 서버 테스트 |
| httpx | `>=0.27` | 0.29.0 | `TestClient`가 사용 |
| coverage | `>=7.6` | 7.18.1 | 서버 커버리지 |
| vitest | `^4.1.12` | 4.1.12 | 화면 테스트 |
| @vitest/coverage-v8 | `^4.1.12` | 4.1.12 | 화면 커버리지 |
| happy-dom | `^21.0.0` | 21.0.4 | 테스트용 DOM |
| @testing-library/react | `^16.0.0` | 16.3.3 | 화면 테스트 도구 |
| @testing-library/user-event | `^14.5.0` | 14.6.15 | 사용자 입력 흉내 |

## CI and Delivery

- GitHub Actions가 외부 하네스의 재사용 워크플로를 부른다(`.github/workflows/`).
- 게이트 설정에 Semgrep 규칙 묶음이 있다(`.sdlc/policy.toml:33-43`).
- Dockerfile, IaC, 배포 설정은 없다. 운영 환경에서 화면 파일을 어떻게 제공하는지도 저장소에 없다.
