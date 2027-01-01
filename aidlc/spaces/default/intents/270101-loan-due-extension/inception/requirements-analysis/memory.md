<!-- INVARIANT: examples are single-line HTML comments so a fresh template parses to total=0 (MEMORY_EMPTY). Do NOT un-comment or split across lines. t100 guards this. -->
> This file is kept up to date automatically while the stage runs.

## Interpretations
<!-- example: 2026-05-29T10:14:32Z — chose REST over GraphQL; the consuming team only needs CRUD, revisit if subscriptions land -->
- 2027-01-01T06:06:58Z — "니가 자율적으로 판단하고 만들어줘"를 이전 단계의 승인과 이후 질문의 위임으로 읽었다; 승인 질문에 대한 답이었고 고칠 점은 없었다. 질문은 AI가 골라 답하지만 승인은 단계마다 사람에게 묻는다.
- 2027-01-01T06:06:58Z — 요청 문장의 연장 주체가 두 가지로 읽혀 빌린 사람과 관리자를 모두 넣었다; 반납을 처리할 수 있는 사람과 같아서 기존 권한 규칙과도 맞는다.

## Deviations
<!-- example: 2026-05-29T10:14:32Z — skipped the optional caching layer the stage prose suggested; the dataset is small enough that it adds risk -->

## Tradeoffs
<!-- example: 2026-05-29T10:14:32Z — picked TDD over BDD this run; the team is unit-first and the domain is well-understood -->
- 2027-01-01T06:06:58Z — 신청일 기준 총 기간 한도 대신 한 번 연장과 30일 한도를 골랐다; 총 기간 한도는 저장할 것이 없어 더 단순하다. 그러나 누가 언제 연장했는지 남지 않고, 신청할 때와 다른 규칙을 새로 알려야 한다.

## Open questions
<!-- example: 2026-05-29T10:14:32Z — confirm the retention window with compliance before the next stage hardens the schema -->
