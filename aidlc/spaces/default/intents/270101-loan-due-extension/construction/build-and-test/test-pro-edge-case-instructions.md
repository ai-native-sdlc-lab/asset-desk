# 경계값 테스트

`unit-test-instructions.md`의 명령으로 함께 돈다. 서버 테스트의 오늘은 2026년 3월 10일(서울)이고 기한은 3월 20일이다.

## Edge Cases

### 새 반납 기한(서버)

| 값 | 결과 | 테스트 |
|---|---|---|
| 지금 기한의 앞날(3월 19일) | 422 | `test_new_due_date_must_be_later_than_the_current_one` |
| 지금 기한(3월 20일) | 422 | 위와 같음 |
| 지금 기한의 다음 날(3월 21일) | 연장됨 | 위와 같음 |
| 오늘부터 30일 뒤(4월 9일) | 연장됨 | `test_new_due_date_is_at_most_30_days_from_today` |
| 오늘부터 31일 뒤(4월 10일) | 422 | 위와 같음 |
| 서울의 자정 전후 | 한도가 하루 달라짐 | `test_30_days_are_counted_from_the_seoul_date` |
| 날짜 빠짐, 빈 문자열, 날짜가 아닌 말 | 422, 바뀌지 않음 | `test_missing_or_malformed_date_changes_nothing` |

### 대여의 상태(서버)

| 상태 | 결과 | 테스트 |
|---|---|---|
| 승인 대기, 반려, 반납 완료 | 409 | `test_loan_that_is_not_on_loan_cannot_be_extended` |
| 기한이 오늘 | 연장됨 | `test_loan_due_today_is_extended_but_an_overdue_one_stays_overdue` |
| 기한이 어제 | 409, 연체 그대로 | 위와 같음 |
| 연장한 기한의 당일과 다음 날 | 당일은 정상, 다음 날부터 연체 | `test_extended_loan_is_overdue_the_day_after_the_new_due_date` |
| 여러 이유가 겹침 | 정한 순서의 첫 이유 | `test_first_reason_in_the_agreed_order_is_reported` |
| 대여 1건과 20건 | 질의 횟수가 같음 | `test_listing_takes_as_many_queries_for_20_loans_as_for_one` |

### 화면

| 경우 | 결과 | 확인 |
|---|---|---|
| 고를 수 있는 첫 날과 마지막 날 | 기한의 다음 날, 오늘부터 30일 뒤 | "새 반납 기한은 기한 다음 날부터 30일 뒤까지이고 한 번뿐이라는 설명이 이어져 있다" |
| 기한이 이미 30일 뒤 | 연장 입력이 없음 | "연장할 수 없는 대여에는 연장 입력과 안내가 없다" |
| 날짜를 고르지 않음 | 버튼이 꺼짐 | "날짜를 골라 연장하면 새 기한과 연장함이 보이고 연장 입력이 사라진다" |
| 범위의 바로 앞날과 바로 뒷날 | 요청이 나가지 않음 | 실제 Chrome에서 확인(B1). 테스트에 쓰는 happy-dom은 날짜 범위를 검사하지 않는다 |
