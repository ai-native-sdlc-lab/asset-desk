# 구현 요약: 남의 연장 기록 조회 막기 (VULN-0001)

`code-generation-plan.md`의 5단계를 모두 마쳤다. 관계없는 직원이 남의 연장 기록을 조회하면 이제 없는 대여와 똑같은 404를 받는다. 첫 시도에 모두 통과해 `patch_attempts`는 올리지 않았다(0번).

## 바꾼 파일

| 파일 | 바뀐 것 |
|---|---|
| `backend/app/services.py` | `get_extension`이 요청한 사람(`actor`)을 받고, `_get_visible_loan`으로 찾은 대여의 기록만 읽는다 |
| `backend/app/main.py` | 연장 기록 조회 경로가 로그인한 사용자를 넘긴다 |
| `backend/tests/test_extensions.py` | 테스트 4개(5건)를 더했다. 지금 있던 테스트는 고치지 않았다 |
| `README.md` | 14행에 빌린 사람이나 관리자가 조회한다고 적었다 |

새 함수, 데이터 모델, 응답 형식, 화면, 의존성, 설정은 바뀌지 않았다.

## 구현하면서 정한 것

- **있던 확인을 그대로 쓴다.** 반납과 연장이 쓰는 `_get_visible_loan`을 첫 줄에서 부른다. 누가 볼 수 있는지를 정하는 곳은 여전히 하나다.
- **확인한 대여로 기록을 찾는다.** 요청에 담긴 번호가 아니라 확인을 통과한 대여의 번호(`loan.id`)로 찾으므로, 확인을 지우면 조회도 되지 않는다.
- **재현 테스트는 연장이 성공했는지 먼저 확인한다.** 연장이 실패해서 404가 나온 것을 막힌 것으로 잘못 보지 않기 위해서다.

## 고치기 전 코드에서 실패한 기록

`(cd backend && uv run --no-sync pytest -q tests/test_extensions.py -k "history or never_extended")`를 고치기 전 코드에서 돌린 결과는 4건 실패, 5건 통과였다. 통과한 것은 지금 있던 연장 기록 테스트 4건과 `test_manager_is_told_that_a_loan_was_never_extended`다.

`test_history_of_someone_elses_loan_is_hidden` (재현 테스트)

```text
AssertionError: assert (200, {'previous_due_date': '2026-03-20', 'new_due_date': '2026-03-25', 'extended_by': 'member', 'extended_at': '2026-03-10T00:00:00Z'}) == (404, {'detail': '대여 내역을 찾을 수 없습니다'})
  At index 0 diff: 200 != 404
```

`test_history_does_not_reveal_which_loans_exist_or_were_extended` (재현 테스트)

```text
AssertionError: assert [(200, {'previous_due_date': '2026-03-20', 'new_due_date': '2026-03-25', 'extended_by': 'member', 'extended_at': '2026-03-10T00:00:00Z'}), (404, {'detail': '연장 기록이 없습니다'}), (404, {'detail': '연장 기록이 없습니다'})] == [(404, {'detail': '연장 기록이 없습니다'}), (404, {'detail': '연장 기록이 없습니다'}), (404, {'detail': '연장 기록이 없습니다'})]
  At index 0 diff: (200, {...}) != (404, {'detail': '연장 기록이 없습니다'})
```

`test_history_of_a_missing_loan_is_a_missing_loan` (`member`, `manager` 두 건이 같다)

```text
AssertionError: assert (404, {'detai...연장 기록이 없습니다'}) == (404, {'detai...을 찾을 수 없습니다'})
  At index 1 diff: {'detail': '연장 기록이 없습니다'} != {'detail': '대여 내역을 찾을 수 없습니다'}
```

## 고친 뒤의 결과

| 검사 | 결과 |
|---|---|
| 이 작업의 테스트(위와 같은 명령) | 9건 통과 |
| 서버 전체 | 83건 통과(지금 있던 78, 새 5) |
| 화면 전체 | 17건 통과 |
| `ruff`, `mypy`, `tsc` | 오류 없음 |

pytest의 경고 1건은 고치기 전에도 나오던 테스트 라이브러리의 안내다. 커버리지는 Build and Test에서 전체 테스트로 잰다.

## 돌리지 않은 테스트

없다.

## 계획과 다른 점

없다. 서버 전체 테스트는 빨리 끝내려고 파일을 나눠 동시에 돌렸다.

## 다음 단계로 넘긴 것

계획에 적은 대로 검사 규칙(NFR2), 결함 기록에 재현 테스트 적기(NFR1.2), 요구사항과 테스트 잇기, 게이트는 Build and Test에서 한다.
