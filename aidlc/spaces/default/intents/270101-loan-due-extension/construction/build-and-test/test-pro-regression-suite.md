# 회귀 테스트 묶음

변경할 때마다 모두 돌린다. 승인받은 확인 명령과 같다.

```bash
(cd backend && uv run --no-sync ruff check . && uv run --no-sync mypy && uv run --no-sync pytest -q) && (cd frontend && npm run typecheck && npm test)
```

| 묶음 | 종류 | 개수 |
|---|---|---|
| `backend/tests/test_auth.py`, `test_items.py`, `test_loans.py` | 통합, API, 경계값 | 전부터 있던 37건 |
| `backend/tests/test_extensions.py` | 통합, API, 경계값 | 37건(함수 25개) |
| `frontend/src/App.test.tsx` | 기능, 날짜 계산 | 17건(전부터 7, 새 10) |

모두 91건이며 1분 안에 끝난다. 게이트는 여기에 더해 `main`에 있던 테스트를 바뀐 코드에서 다시 돌린다.

화면과 서버를 함께 띄우는 확인(B1~B3)은 자동이 아니어서 이 묶음에 없다. 연장 입력의 모양이나 폼을 바꾸면 `integration-test-instructions.md`대로 다시 확인한다.
