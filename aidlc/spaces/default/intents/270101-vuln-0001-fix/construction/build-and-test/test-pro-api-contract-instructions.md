# API 테스트

바뀐 API는 `GET /api/loans/{loan_id}/extension` 하나다. 성공한 응답의 형식은 그대로이고, 거절하는 경우가 달라졌다.

`unit-test-instructions.md`의 명령으로 돌린다.

```bash
(cd backend && uv run --no-sync pytest -q tests/test_extensions.py -k "history or never_extended")
```

## API Positive and Negative

### 성공

| 요청 | 응답 | 테스트 |
|---|---|---|
| 빌린 사람과 관리자가 연장된 대여를 조회(관리자가 대신 연장) | 200, 이전 기한, 새 기한, 연장한 사람, 시각 | `test_history_shows_both_due_dates_who_extended_and_when` |

### 거절

| 요청 | 응답 | 테스트 |
|---|---|---|
| 관계없는 직원이 연장된 남의 대여를 조회 | 404 "대여 내역을 찾을 수 없습니다" | `test_history_of_someone_elses_loan_is_hidden` |
| 관계없는 직원이 연장된 대여, 연장한 적 없는 대여, 없는 번호를 조회 | 셋의 상태 코드와 본문이 같음 | `test_history_does_not_reveal_which_loans_exist_or_were_extended` |
| 직원이나 관리자가 없는 번호를 조회 | 404 "대여 내역을 찾을 수 없습니다" | `test_history_of_a_missing_loan_is_a_missing_loan` |
| 빌린 사람이 연장한 적 없는 자기 대여를 조회 | 404 "연장 기록이 없습니다" | `test_history_of_a_loan_never_extended_is_not_found` |
| 관리자가 연장한 적 없는 대여를 조회 | 404 "연장 기록이 없습니다" | `test_manager_is_told_that_a_loan_was_never_extended` |
| 로그인하지 않음 | 401 "로그인이 필요합니다" | `test_history_requires_login` |

요청 본문이 없는 조회라 잘못된 본문은 시험할 것이 없다. 요청 횟수를 제한하는 기능은 앱에 없다.
