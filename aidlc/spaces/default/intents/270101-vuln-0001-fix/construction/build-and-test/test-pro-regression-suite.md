# 회귀 테스트 묶음

변경할 때마다 모두 돌린다.

```bash
(cd backend && uv run --no-sync ruff check . && uv run --no-sync mypy && uv run --no-sync pytest -q) && (cd frontend && npm run typecheck && npm test)
```

| 묶음 | 종류 | 개수 |
|---|---|---|
| `backend/tests/test_auth.py`, `test_items.py`, `test_loans.py` | 통합, API, 경계값 | 전부터 있던 37건 |
| `backend/tests/test_extensions.py` | 통합, API, 경계값 | 46건(전부터 41, 새 5) |
| `frontend/src/App.test.tsx` | 기능, 날짜 계산 | 전부터 있던 17건 |

모두 100건이다.

## VULN-0001의 재발을 막는 것

| 막는 것 | 무엇을 찾나 |
|---|---|
| `test_history_of_someone_elses_loan_is_hidden` | 관계없는 직원이 남의 연장 기록을 받는 것. 고치기 전 코드에서 실패한다 |
| `test_history_does_not_reveal_which_loans_exist_or_were_extended` | 응답의 차이로 남의 대여가 있는지 드러나는 것. 고치기 전 코드에서 실패한다 |
| `.sdlc/rules/vuln-0001.yaml` | `services.py`에서 대여 번호를 받고 누구의 대여인지 확인하지 않는 함수. 이름과 상관없다 |

앞의 두 테스트는 결함 기록 `.sdlc/defects/VULN-0001.toml`에 적혀 있고, 규칙은 병합할 때마다 게이트가 돌린다.
