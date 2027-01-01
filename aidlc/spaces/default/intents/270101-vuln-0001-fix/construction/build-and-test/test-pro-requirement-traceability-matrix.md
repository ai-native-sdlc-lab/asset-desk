# 요구사항과 테스트

`requirements.md`의 기능 요구사항과 `nfr-requirements/`의 비기능 요구사항을 확인하는 테스트다. 테스트는 모두 `backend/tests/test_extensions.py`에 있다.

게이트가 읽는 `.sdlc/trace.toml`에서는 새 테스트를 REQ-007(직원은 자기 대여만, 관리자는 모든 대여를 본다)과 REQ-013(연장 기록 조회)에 이었다.

## Requirement Traceability

| requirement-id | test-ids | status |
|---|---|---|
| FR1.1 | `test_history_of_someone_elses_loan_is_hidden` | 통과 |
| FR1.2 | `test_history_does_not_reveal_which_loans_exist_or_were_extended` | 통과 |
| FR1.3 | `test_history_of_a_missing_loan_is_a_missing_loan` | 통과 |
| FR2.1 | `test_history_shows_both_due_dates_who_extended_and_when` | 통과 |
| FR2.2 | `test_history_of_a_loan_never_extended_is_not_found`, `test_manager_is_told_that_a_loan_was_never_extended` | 통과 |
| FR2.3 | `test_history_requires_login` | 통과 |
| NFR1.1 | `test_history_of_someone_elses_loan_is_hidden`, `test_history_does_not_reveal_which_loans_exist_or_were_extended` | 통과 |

테스트 하나로 확인하지 않는 요구사항은 다음과 같다. 결과는 `build-and-test-summary.md`에 있다.

- FR3.1(README 문장)은 사람이 읽어 확인한다.
- NFR1.2(결함 기록)와 NFR2.1~NFR2.3(검사 규칙)은 기록을 보고 규칙을 직접 돌려 확인한다.
- NFR3.1~NFR3.4(기존 동작, 저장 구조, 린트, 커버리지)는 전체 검사와 게이트로 확인한다.
