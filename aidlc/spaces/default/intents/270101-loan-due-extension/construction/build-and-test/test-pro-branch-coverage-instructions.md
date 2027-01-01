# 분기 커버리지

## 재는 방법

게이트가 줄과 분기를 함께 잰다. 커밋하지 않은 변경까지 담아 `main`과 비교한다.

```bash
bun .claude/tools/aidlc-sensor-sdlc-gate.ts --output-path aidlc/spaces/default/intents/270101-loan-due-extension/construction/build-and-test/build-and-test-summary.md
```

한쪽만 빠르게 볼 때는 다음을 쓴다.

```bash
(cd backend && uv run --no-sync coverage run --branch --source=app -m pytest -q && uv run --no-sync coverage report -m)
(cd frontend && npx vitest run --coverage.enabled --coverage.provider=v8 --coverage.include='src/**')
```

기준은 `test-pro-testability-requirements.md`의 "Coverage Targets"다: 변경한 줄 80%, 변경한 분기 70%, 전체 하락 1.0 이내.

## Branch Coverage

이번에 생긴 갈림길과 양쪽을 지나는 테스트다.

### 서버(`services.py`)

| 갈림길 | 지나는 테스트 |
|---|---|
| 대여 중인가 | `test_loan_that_is_not_on_loan_cannot_be_extended` / `test_borrower_extends_and_only_the_due_date_changes` |
| 연체되었나 | `test_loan_due_today_is_extended_but_an_overdue_one_stays_overdue` |
| 이미 연장했나 | `test_second_extension_is_refused_whoever_went_first` |
| 새 기한이 지금보다 늦은가 | `test_new_due_date_must_be_later_than_the_current_one` |
| 30일 이내인가 | `test_new_due_date_is_at_most_30_days_from_today` |
| 기한을 바꾸는 사이 대여가 바뀌었나 | `test_extension_loses_to_the_request_that_finished_first`, `test_due_date_changed_for_an_unknown_reason_is_refused` |
| 저장이 실패한 이유가 이미 있는 기록인가 | `test_record_that_appeared_while_saving_means_already_extended` / `test_failure_to_save_the_record_keeps_the_old_due_date` |

### 화면(`LoanTable.tsx`)

| 갈림길 | 지나는 테스트 |
|---|---|
| 연장 입력을 보일까(대여 중, 연체, 연장 여부, 고를 날짜) | "연장할 수 없는 대여에는 연장 입력과 안내가 없다", "기한이 오늘인 대여에도 연장 입력이 있다" |
| "(연장함)"을 보일까 | "연장함은 연장한 대여에만 상태와 상관없이 보인다" |
| 버튼을 끌까(처리 중, 빈 날짜) | "처리하는 동안에는 연장 버튼이 꺼져 두 번 눌러도 한 번만 보낸다", "날짜를 골라 연장하면 새 기한과 연장함이 보이고 연장 입력이 사라진다" |
