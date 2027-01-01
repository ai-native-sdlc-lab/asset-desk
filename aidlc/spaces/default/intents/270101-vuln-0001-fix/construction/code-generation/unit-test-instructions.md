# 테스트 방법: 남의 연장 기록 조회 막기

## 도구와 준비

새로 설치하거나 설정할 것이 없다. 지금 있는 pytest와 FastAPI의 `TestClient`를 쓴다(`backend/pyproject.toml`). 의존성이 없으면 `backend`에서 `uv sync --locked`를 한 번 돌린다.

## 실행

모두 작업 폴더의 맨 위에서 그대로 실행한다.

### 시작하기 전에

첫 테스트를 쓰기 전에 도구가 돌고 지금 있는 연장 기록 테스트가 통과하는지 확인한다.

```bash
(cd backend && uv run --no-sync pytest -q tests/test_extensions.py -k history)
```

### 이 작업의 테스트

새 테스트 4개(5건)와 지금 있는 연장 기록 테스트가 함께 돈다. 연장 기록 조회를 다루는 테스트는 모두 이름에 `history`가 들어가는데, `test_manager_is_told_that_a_loan_was_never_extended`만 들어가지 않아 따로 적는다.

```bash
(cd backend && uv run --no-sync pytest -q tests/test_extensions.py -k "history or never_extended")
```

## 테스트의 양

테스트 전략은 Minimal이다. 요구사항마다 하나씩이며, 취약점을 재현하는 테스트가 꼭 들어간다. 취약점이 HTTP 경로와 업무 규칙 사이에 있어서, 이를 재현할 수 있는 가장 좁은 수준이 API 테스트다.

## 커버리지 목표

팀의 기준은 변경한 줄 80%, 변경한 분기 70%, 전체 하락 1.0 이내다. 프로젝트 전체에 대한 기준이므로 Build and Test가 전체 테스트를 돌려 확인한다. 위의 명령은 커버리지를 재지 않는다.

## 가짜로 바꾸는 것

시계(`conftest.py`의 `Clock`)뿐이다. DB는 테스트마다 새로 만드는 진짜 SQLite 파일이고, 함수를 바꿔치기하지 않는다.

## 테스트 데이터

- 사용자와 비품은 `conftest.py`의 것을 쓴다. 빌린 사람은 `member`, 관계없는 직원은 `login("other")`, 관리자는 `manager`다.
- 승인된 대여와 연장은 `test_extensions.py`에 있는 `approved_loan`과 `extend`로, 조회는 `read_history`로 한다.
- 없는 대여 번호는 지금 있는 테스트처럼 999를 쓴다.
- 기대하는 문구는 `NOT_FOUND`에 이미 있다.

## 지킬 것

- 지금 있는 테스트를 고치거나 지우지 않는다. 게이트가 `main`의 테스트를 바뀐 코드에서 그대로 돌린다.
- 재현 테스트는 이미 있는 HTTP 경로만 부른다. 게이트가 고치기 전 코드에서 다시 돌려 실패하는지 확인한다.
- 기준을 낮추거나 검사를 꺼서 통과시키지 않는다. 지킬 수 없으면 그대로 알린다.
