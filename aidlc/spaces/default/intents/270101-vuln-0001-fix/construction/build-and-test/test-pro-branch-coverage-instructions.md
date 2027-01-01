# 분기 커버리지

## 재는 방법

병합 검사(게이트)가 줄과 분기를 함께 잰다. 커밋하지 않은 변경까지 담아 `main`과 비교한다.

```bash
bun .claude/tools/aidlc-sensor-sdlc-gate.ts --output-path aidlc/spaces/default/intents/270101-vuln-0001-fix/construction/build-and-test/build-and-test-summary.md
```

서버만 빠르게 볼 때는 다음을 쓴다.

```bash
(cd backend && uv run --no-sync coverage run --branch --source=app -m pytest -q && uv run --no-sync coverage report -m)
```

기준은 `test-pro-testability-requirements.md`의 "Coverage Targets"다: 변경한 줄 80%, 변경한 분기 70%, 전체 하락 1.0 이내.

## Branch Coverage

`code-generation-plan.md`대로 고친 `get_extension`이 지나는 갈림길과, 양쪽을 지나는 테스트다. 새 갈림길은 없다. 있던 확인(`_get_visible_loan`)을 부르면서 이 경로에도 앞의 두 갈림길이 생겼다.

| 갈림길 | 지나는 테스트 |
|---|---|
| 대여가 있는가(`_get_visible_loan`) | `test_history_of_a_missing_loan_is_a_missing_loan` / `test_history_shows_both_due_dates_who_extended_and_when` |
| 빌린 사람이나 관리자인가(`_get_visible_loan`) | `test_history_of_someone_elses_loan_is_hidden` / `test_history_shows_both_due_dates_who_extended_and_when`(`member`, `manager`) |
| 연장 기록이 있는가(`get_extension`) | `test_history_of_a_loan_never_extended_is_not_found`, `test_manager_is_told_that_a_loan_was_never_extended` / `test_history_shows_both_due_dates_who_extended_and_when` |
