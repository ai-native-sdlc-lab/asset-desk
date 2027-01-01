# 통합 테스트 방법

작업 단위가 하나라서 단위 사이의 연동은 없다. 이어지는 곳은 두 군데다.

| 이어지는 곳 | 확인하는 방법 |
|---|---|
| API와 DB | 서버 테스트가 HTTP 요청과 실제 SQLite 파일로 확인한다 |
| 화면과 API | 실제 서버와 묶은 화면을 띄워 Chrome에서 확인한다 |

## API와 DB

```bash
(cd backend && uv run --no-sync pytest -q)
```

테스트마다 새 DB 파일을 쓰고 가짜는 시계뿐이다. 준비할 것이 없다. `test-pro-test-harness-design.md`에서 정한 방식이다.

| 경계 | 테스트(`tests/test_extensions.py`) |
|---|---|
| 기한과 기록을 함께 저장한다 | `test_record_keeps_both_due_dates_who_extended_and_when`, `test_failure_to_save_the_record_keeps_the_old_due_date` |
| 겹친 요청 | `test_only_one_of_simultaneous_extensions_succeeds`, `test_extension_loses_to_the_request_that_finished_first` |
| 전에 만든 DB | `test_starting_on_an_old_database_only_adds_the_extension_table`, `test_old_loan_is_extended_and_stays_extended_after_a_restart` |
| 목록의 질의 횟수 | `test_listing_takes_as_many_queries_for_20_loans_as_for_one` |

## 화면과 API

자동 테스트가 없어 Build and Test에서 한 번 직접 확인한다.

1. 임시 DB를 `DATABASE_URL`로 정하고 `python -m app.manage create-user`로 관리자와 직원을 만든다.
2. 서버를 8000번 포트에서 켠다.
3. `npm run build`로 묶은 화면을 `npx vite preview`로 띄운다. `/api`는 서버로 넘어간다.
4. Chrome에서 B1~B3을 확인하고 서버로 나간 요청을 함께 본다.
5. 서버와 화면을 끄고 임시 DB를 지운다.

| ID | 확인할 것 | 합격 |
|---|---|---|
| B1 | 범위 밖의 날짜를 키보드로 넣고 연장을 누른다 | 요청이 나가지 않는다 |
| B2 | 360px과 1024px에서 표의 너비를 잰다 | 1024px에서 가로로 밀리지 않는다 |
| B3 | 키보드만으로 연장한다 | 새 기한과 "(연장함)"이 보인다 |
