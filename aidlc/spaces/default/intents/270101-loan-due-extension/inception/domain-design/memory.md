<!-- INVARIANT: examples are single-line HTML comments so a fresh template parses to total=0 (MEMORY_EMPTY). Do NOT un-comment or split across lines. t100 guards this. -->
> This file is kept up to date automatically while the stage runs.

## Interpretations
<!-- example: 2026-05-29T10:14:32Z — chose REST over GraphQL; the consuming team only needs CRUD, revisit if subscriptions land -->

- 2027-01-01T06:19:55Z — 질문 세 개의 답을 AI가 골랐다; 사람이 앞으로의 질문을 맡겼다
- 2027-01-01T06:19:55Z — 파일의 층이 아니라 맡은 일로 컴포넌트를 묶었다; 지금 코드는 층으로만 나뉘어 있어 어떤 데이터를 누가 책임지는지 드러나지 않는다

## Deviations
<!-- example: 2026-05-29T10:14:32Z — skipped the optional caching layer the stage prose suggested; the dataset is small enough that it adds risk -->

## Tradeoffs
<!-- example: 2026-05-29T10:14:32Z — picked TDD over BDD this run; the team is unit-first and the domain is well-understood -->

- 2027-01-01T06:19:55Z — 한 번만이라는 제한을 DB에도 두었다; 한도를 늘리려면 인덱스를 지워야 하지만 코드의 실수까지 막는다

## Open questions
<!-- example: 2026-05-29T10:14:32Z — confirm the retention window with compliance before the next stage hardens the schema -->
