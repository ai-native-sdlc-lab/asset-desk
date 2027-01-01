<!-- INVARIANT: examples are single-line HTML comments so a fresh template parses to total=0 (MEMORY_EMPTY). Do NOT un-comment or split across lines. t100 guards this. -->
> This file is kept up to date automatically while the stage runs.

## Interpretations
<!-- example: 2026-05-29T10:14:32Z — chose REST over GraphQL; the consuming team only needs CRUD, revisit if subscriptions land -->

## Deviations
<!-- example: 2026-05-29T10:14:32Z — skipped the optional caching layer the stage prose suggested; the dataset is small enough that it adds risk -->

- 2027-01-01T07:35:43Z — 게이트가 막아서 코드 생성으로 한 번 되돌린다(G3, G6); 두 수정은 저장소 사본에서 게이트로 먼저 확인했다
- 2027-01-01T07:35:43Z — G1은 되돌림에 넣지 않았다; 정책이 모르는 종류의 파일(`.tsv`)이라 정책을 바꿀지 사람이 정해야 한다
- 2027-01-01T09:26:04Z — 2차에서 G3, G6이 풀리고 G1만 남음; 정책에 한 줄을 더하면 풀리는 것을 저장소 밖의 임시 사본에서 확인했고 프로젝트의 정책은 건드리지 않았다
- 2027-01-01T09:37:30Z — 사람이 정책 PR #3을 병합해 G1이 풀림; `main`을 빨리 감기로 반영하고 게이트만 다시 돌렸다. 코드는 2차와 같아 브라우저 확인은 되풀이하지 않았다

## Tradeoffs
<!-- example: 2026-05-29T10:14:32Z — picked TDD over BDD this run; the team is unit-first and the domain is well-understood -->

## Open questions
<!-- example: 2026-05-29T10:14:32Z — confirm the retention window with compliance before the next stage hardens the schema -->
