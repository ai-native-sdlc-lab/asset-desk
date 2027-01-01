# 빌드 방법

`code-summary.md`에 적힌 것처럼 이번 기능은 의존성과 설정을 바꾸지 않았다. 빌드하는 방법도 전과 같다.

## 준비

Python 3.12 이상, uv, Node 20 이상이 필요하다.

```bash
(cd backend && uv sync --locked)
(cd frontend && npm ci)
```

환경 변수는 없어도 된다. DB를 다른 곳에 두려면 `DATABASE_URL`을 정한다. 기본값은 `backend/asset_desk.db`다.

## 빌드

서버는 빌드할 것이 없다. 화면만 묶는다.

```bash
(cd frontend && npm run build)
```

타입 검사를 한 뒤 `frontend/dist`에 파일을 만든다. 이 폴더는 저장소에 넣지 않는다.

## 확인

| 확인할 것 | 방법 |
|---|---|
| 화면이 묶였다 | 위 명령이 오류 없이 끝나고 `dist/index.html`이 생긴다 |
| 서버가 시작된다 | `(cd backend && uv run uvicorn app.main:create_app --factory)`를 켜고 `http://127.0.0.1:8000/docs`에 `/api/loans/{loan_id}/extend`가 보인다 |

처음 시작할 때 `loan_extensions` 테이블이 생긴다. 이미 쓰던 DB에서도 그렇고, 전에 있던 테이블과 데이터는 바뀌지 않는다. DB를 바꾸는 명령을 따로 돌리지 않는다.

## 자주 만나는 문제

| 증상 | 할 일 |
|---|---|
| `uv run --no-sync`가 모듈을 찾지 못한다 | `uv sync --locked`를 먼저 돌린다 |
| 화면에 "서버에 연결하지 못했습니다"가 보인다 | 서버를 8000번 포트에서 켠다. 개발용 화면은 `/api`를 그곳으로 넘긴다 |
| 헤드리스 Chrome이 로컬 주소를 열다가 멈춘다 | `--password-store=basic`을 붙인다. 데스크톱의 암호 저장소를 기다리는 것이다 |
