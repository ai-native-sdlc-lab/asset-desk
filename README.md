# asset-desk

사내 비품을 빌리고 돌려주는 과정을 관리하는 웹 앱이다. FastAPI와 SQLAlchemy로 만든 API(`backend`)와 React 화면(`frontend`)으로 되어 있다.

## 업무 규칙

- 로그인은 8시간 동안 유지된다.
- 관리자만 비품을 등록한다. 이름은 1~100자이고 겹칠 수 없으며, 보유 수량은 1~1000개다.
- 로그인한 사용자는 누구나 대여를 신청한다. 한 번에 1~5개까지, 반납 기한은 오늘부터 30일 이내다.
- 신청과 승인 시점에 모두 재고를 확인한다. 재고는 승인할 때 줄고 반납할 때 돌아온다.
- 관리자만 승인하거나 반려한다. 자기 신청은 처리할 수 없고, 반려에는 사유가 필요하다.
- 반납은 빌린 사람이나 관리자가 처리한다.
- 반납 기한은 빌린 사람이나 관리자가 승인 없이 한 번만 연장한다. 대여 중이고 연체되지 않아야 하며, 새 기한은 지금 기한보다 늦고 오늘부터 30일 이내다.
- 연장한 대여는 빌린 사람이나 관리자가 이전 기한과 새 기한, 연장한 사람과 시각을 조회할 수 있다.
- 직원은 자기 대여만, 관리자는 모든 대여를 본다.
- 반납 기한 다음 날부터 연체다. 날짜는 서울 시간을 따른다.

## 실행

Python 3.12 이상, [uv](https://docs.astral.sh/uv/), Node 20 이상이 필요하다.

```sh
cd backend
uv sync
uv run python -m app.manage create-user boss --role manager   # 비밀번호는 10자 이상
uv run uvicorn app.main:create_app --factory
```

```sh
cd frontend
npm ci
npm run dev
```

DB는 기본으로 `backend/asset_desk.db`(SQLite)를 쓰며 `DATABASE_URL`로 바꾼다.

## 검사

```sh
cd backend && uv run ruff check . && uv run mypy && uv run pytest
cd frontend && npm run typecheck && npm test
```

## 알려진 한계

- 로그인 시도 횟수를 제한하지 않는다.
- DB 스키마를 바꾸는 마이그레이션 도구가 없다.
- SQLite에서만 시험했다.

## 병합 절차

이 저장소는 [ai-native-sdlc](https://github.com/ai-native-sdlc-lab/ai-native-sdlc) 하네스를 시험하는 샘플이다. PR은 `quality-gate`를 통과하고 역할별 승인을 받아야 병합된다. 기준은 `.sdlc/policy.toml`에 있다. 한 사람이 모든 역할을 맡으므로 승인 기록은 **모의 역할**이다.
