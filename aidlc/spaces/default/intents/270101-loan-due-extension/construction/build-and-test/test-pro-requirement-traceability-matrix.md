# 요구사항과 테스트

`requirements.md`의 기능 요구사항과 `nfr-requirements/`의 비기능 요구사항을 확인하는 테스트다. 게이트가 읽는 `.sdlc/trace.toml`은 FR1~FR4를 REQ-009~REQ-012로 잇는다.

이름이 영어인 것은 `backend/tests/test_extensions.py`, 한국어 문장인 것은 `frontend/src/App.test.tsx`에 있다.

## Requirement Traceability

| requirement-id | test-ids | status |
|---|---|---|
| FR1.1 | `test_borrower_extends_and_only_the_due_date_changes`, `날짜를 골라 연장하면 새 기한과 연장함이 보이고 연장 입력이 사라진다` | 통과 |
| FR1.2 | `test_manager_extends_loans_of_others_and_their_own`, `관리자는 남의 대여도 연장한다` | 통과 |
| FR1.3 | `test_borrower_extends_and_only_the_due_date_changes`, `test_extended_loan_is_overdue_the_day_after_the_new_due_date` | 통과 |
| FR1.4 | `test_loan_of_someone_else_looks_like_a_missing_one` | 통과 |
| FR2.1 | `test_loan_that_is_not_on_loan_cannot_be_extended` | 통과 |
| FR2.2 | `test_loan_due_today_is_extended_but_an_overdue_one_stays_overdue` | 통과 |
| FR2.3 | `test_new_due_date_must_be_later_than_the_current_one` | 통과 |
| FR2.4 | `test_new_due_date_is_at_most_30_days_from_today`, `test_30_days_are_counted_from_the_seoul_date` | 통과 |
| FR2.5 | `test_second_extension_is_refused_whoever_went_first` | 통과 |
| FR2.6 | `test_first_reason_in_the_agreed_order_is_reported`, `test_due_date_changed_for_an_unknown_reason_is_refused` | 통과 |
| FR3.1 | `test_record_keeps_both_due_dates_who_extended_and_when`, `test_database_refuses_a_second_record_of_the_same_loan` | 통과 |
| FR3.2 | `test_list_tells_extended_loans_from_the_others`, `test_loan_responses_only_gain_whether_it_was_extended` | 통과 |
| FR4.1 | `새 반납 기한은 기한 다음 날부터 30일 뒤까지이고 한 번뿐이라는 설명이 이어져 있다`, `기한이 오늘인 대여에도 연장 입력이 있다`, `처리하는 동안에는 연장 버튼이 꺼져 두 번 눌러도 한 번만 보낸다` | 통과 |
| FR4.2 | `연장할 수 없는 대여에는 연장 입력과 안내가 없다` | 통과 |
| FR4.3 | `날짜를 골라 연장하면 새 기한과 연장함이 보이고 연장 입력이 사라진다`, `연장함은 연장한 대여에만 상태와 상관없이 보인다` | 통과 |
| FR4.4 | `연장이 거절되면 서버의 이유가 보이고 고른 날짜가 남으며 목록을 다시 읽지 않는다`, `서버에 연결하지 못해도 고른 날짜가 남는다` | 통과 |
| NFR1.1 | `test_only_one_of_simultaneous_extensions_succeeds` | 통과 |
| NFR1.2 | `test_extension_loses_to_the_request_that_finished_first` | 통과 |
| NFR1.3 | `test_only_one_of_simultaneous_extensions_succeeds`, `test_extension_loses_to_the_request_that_finished_first` | 통과 |
| NFR2.1 | `test_failure_to_save_the_record_keeps_the_old_due_date` | 통과 |
| NFR2.2 | `test_record_that_appeared_while_saving_means_already_extended`, `test_failure_to_save_the_record_keeps_the_old_due_date` | 통과 |
| NFR3.1 | `test_starting_on_an_old_database_only_adds_the_extension_table`, `test_old_loan_is_extended_and_stays_extended_after_a_restart` | 통과 |
| NFR3.2 | `test_old_loan_is_extended_and_stays_extended_after_a_restart` | 통과 |
| NFR4.1 | `test_extending_requires_login` | 통과 |
| NFR4.2 | `test_loan_of_someone_else_looks_like_a_missing_one` | 통과 |
| NFR4.3 | `test_missing_or_malformed_date_changes_nothing`, `test_loan_that_is_not_on_loan_cannot_be_extended`, `test_second_extension_is_refused_whoever_went_first`, `test_new_due_date_is_at_most_30_days_from_today` | 통과 |
| NFR4.4 | `test_loan_responses_only_gain_whether_it_was_extended` | 통과 |
| NFR5.1 | `test_listing_takes_as_many_queries_for_20_loans_as_for_one` | 통과 |
| NFR6.1 | `새 반납 기한은 기한 다음 날부터 30일 뒤까지이고 한 번뿐이라는 설명이 이어져 있다` | 통과 |
| NFR6.2 | `키보드만으로 연장한다` | 통과 |

NFR7(기존 검사와 커버리지)은 테스트 하나가 아니라 전체 검사와 게이트로 확인한다. 결과는 `build-and-test-summary.md`에 있다.

테스트가 없는 기능 요구사항은 없다.
