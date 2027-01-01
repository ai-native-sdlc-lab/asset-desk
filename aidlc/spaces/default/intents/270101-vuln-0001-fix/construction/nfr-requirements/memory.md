<!-- INVARIANT: examples are single-line HTML comments so a fresh template parses to total=0 (MEMORY_EMPTY). Do NOT un-comment or split across lines. t100 guards this. -->
> This file is kept up to date automatically while the stage runs.

## Interpretations
<!-- example: 2026-05-29T10:14:32Z — chose REST over GraphQL; the consuming team only needs CRUD, revisit if subscriptions land -->

- 2027-01-01T12:45:00Z — "확인"을 `_get_visible_loan`이나 `_get_loan_to_decide`로 대여를 찾는 것으로 정의했다; 검사 규칙의 합격 기준을 코드의 모양으로 잴 수 있게 하려는 것이다

## Deviations
<!-- example: 2026-05-29T10:14:32Z — skipped the optional caching layer the stage prose suggested; the dataset is small enough that it adds risk -->

## Tradeoffs
<!-- example: 2026-05-29T10:14:32Z — picked TDD over BDD this run; the team is unit-first and the domain is well-understood -->

- 2027-01-01T12:45:00Z — 규칙 초안을 임시 복사본에 돌려 NFR2.1~NFR2.3을 이룰 수 있는지 먼저 확인했다; 지금 코드에서 `get_extension`만 걸리고 일부러 만든 두 함수도 걸렸다. 실제 규칙은 Build and Test에서 만든다

## Open questions
<!-- example: 2026-05-29T10:14:32Z — confirm the retention window with compliance before the next stage hardens the schema -->
