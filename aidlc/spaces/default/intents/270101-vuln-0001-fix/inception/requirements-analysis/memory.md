<!-- INVARIANT: examples are single-line HTML comments so a fresh template parses to total=0 (MEMORY_EMPTY). Do NOT un-comment or split across lines. t100 guards this. -->
> This file is kept up to date automatically while the stage runs.

## Interpretations
<!-- example: 2026-05-29T10:14:32Z — chose REST over GraphQL; the consuming team only needs CRUD, revisit if subscriptions land -->

- 2027-01-01T12:36:30Z — 새 규칙이 아니라 REQ-007이 빠진 자리로 보았다; README에 이미 "직원은 자기 대여만, 관리자는 모든 대여를 본다"가 있어 REQ-013의 `revision`을 올리지 않는다
- 2027-01-01T12:36:30Z — 없는 대여 번호의 문구가 "대여 내역을 찾을 수 없습니다"로 바뀌는 것을 FR1.3으로 따로 적었다; 남의 대여와 없는 대여를 구분할 수 없게 하려면 둘의 본문까지 같아야 한다

## Deviations
<!-- example: 2026-05-29T10:14:32Z — skipped the optional caching layer the stage prose suggested; the dataset is small enough that it adds risk -->

## Tradeoffs
<!-- example: 2026-05-29T10:14:32Z — picked TDD over BDD this run; the team is unit-first and the domain is well-understood -->

## Open questions
<!-- example: 2026-05-29T10:14:32Z — confirm the retention window with compliance before the next stage hardens the schema -->
