<!-- INVARIANT: examples are single-line HTML comments so a fresh template parses to total=0 (MEMORY_EMPTY). Do NOT un-comment or split across lines. t100 guards this. -->
> This file is kept up to date automatically while the stage runs.

## Interpretations
<!-- example: 2026-05-29T10:14:32Z — chose REST over GraphQL; the consuming team only needs CRUD, revisit if subscriptions land -->

- 2027-01-01T12:12:40Z — 깊이 읽을 범위를 `backend/app`, `backend/tests`, `backend/pyproject.toml`로 정함; 취약한 조회 기능과 권한 검사, 그 테스트가 모두 여기에 있고 화면은 이 기능을 부르지 않는다
- 2027-01-01T12:12:40Z — 기존 문서는 기한 연장 기능(REQ-009~REQ-012)이 들어오기 전 커밋 `6a90a51`에서 만든 것이었다; 그 기능에 관한 틀린 문장도 이번에 함께 고쳤다

## Deviations
<!-- example: 2026-05-29T10:14:32Z — skipped the optional caching layer the stage prose suggested; the dataset is small enough that it adds risk -->

## Tradeoffs
<!-- example: 2026-05-29T10:14:32Z — picked TDD over BDD this run; the team is unit-first and the domain is well-understood -->

## Open questions
<!-- example: 2026-05-29T10:14:32Z — confirm the retention window with compliance before the next stage hardens the schema -->
