# API 테스트

새 API는 `POST /api/loans/{loan_id}/extend` 하나다. 요청은 `{"due_date": "YYYY-MM-DD"}`, 성공한 응답은 바뀐 대여다. 대여를 돌려주는 다른 응답에는 `extended`만 더해졌다.

```bash
(cd backend && uv run --no-sync pytest -q tests/test_extensions.py)
```

## API Positive and Negative

### 성공

| 요청 | 응답 | 테스트 |
|---|---|---|
| 빌린 사람이 연장 | 200, 기한만 바뀜 | `test_borrower_extends_and_only_the_due_date_changes` |
| 관리자가 자기 대여와 남의 대여를 연장 | 200 | `test_manager_extends_loans_of_others_and_their_own` |
| 대여 조회 | 200, `extended`만 늘어남 | `test_loan_responses_only_gain_whether_it_was_extended` |

### 거절

| 요청 | 응답 | 테스트 |
|---|---|---|
| 로그인하지 않음, 로그인이 끝남 | 401 | `test_extending_requires_login` |
| 남의 대여, 없는 대여 | 404, 둘의 내용이 같음 | `test_loan_of_someone_else_looks_like_a_missing_one` |
| 대여 중이 아님 | 409 | `test_loan_that_is_not_on_loan_cannot_be_extended` |
| 연체됨 | 409 | `test_loan_due_today_is_extended_but_an_overdue_one_stays_overdue` |
| 이미 연장함 | 409 | `test_second_extension_is_refused_whoever_went_first` |
| 기한이 늦지 않음, 30일을 넘음 | 422 | `test_new_due_date_must_be_later_than_the_current_one`, `test_new_due_date_is_at_most_30_days_from_today` |
| 날짜가 없거나 날짜가 아님 | 422 | `test_missing_or_malformed_date_changes_nothing` |
| 저장 실패 | 500, 바뀌지 않음 | `test_failure_to_save_the_record_keeps_the_old_due_date` |

요청 횟수를 제한하는 기능은 앱에 없어 시험하지 않는다.
