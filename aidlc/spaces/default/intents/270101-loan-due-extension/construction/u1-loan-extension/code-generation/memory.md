<!-- INVARIANT: examples are single-line HTML comments so a fresh template parses to total=0 (MEMORY_EMPTY). Do NOT un-comment or split across lines. t100 guards this. -->
> This file is kept up to date automatically while the stage runs.

## Interpretations
<!-- example: 2026-05-29T10:14:32Z — chose REST over GraphQL; the consuming team only needs CRUD, revisit if subscriptions land -->
- 2027-01-01T06:54:55Z — 테스트 먼저 쓰는 순서를 층이 아니라 요구사항 묶음으로 나눔; 팀 규칙이 서버를 HTTP 요청으로만 시험하게 해서 업무 규칙과 API를 따로 시험할 수 없다
- 2027-01-01T06:54:55Z — README 수정을 계획에 넣음; 업무 규칙이 바뀌면 README도 같은 PR에서 고친다는 팀 규칙에 따른다

## Deviations
<!-- example: 2026-05-29T10:14:32Z — skipped the optional caching layer the stage prose suggested; the dataset is small enough that it adds risk -->
- 2027-01-01T06:54:55Z — 화면 요소에 data-testid를 달지 않기로 함; 지금 테스트가 이름과 역할로 찾고 그 이름이 NFR6의 요구사항이다
- 2027-01-01T07:15:49Z — 전에 만든 DB의 테이블 문장에서 줄 끝 빈칸이 빠짐; 파일 도구가 지우며 나머지는 바꾸기 전 코드의 문장과 같다

## Tradeoffs
<!-- example: 2026-05-29T10:14:32Z — picked TDD over BDD this run; the team is unit-first and the domain is well-understood -->
- 2027-01-01T07:15:49Z — 쓰자마자 통과한 테스트 일곱 개는 코드를 잠시 깨뜨려 실패를 확인함; 이미 있는 동작을 지키는 테스트라 먼저 실패시킬 수 없었다

- 2027-01-01T09:20:40Z — `Loan.extended`를 선택 항목으로 바꿈; `main`의 화면 테스트가 바뀐 코드에서도 그대로 돌아야 하며, 빠뜨린 것을 타입 검사가 잡지 못하는 대신 화면 테스트가 잡는다

## Open questions
<!-- example: 2026-05-29T10:14:32Z — confirm the retention window with compliance before the next stage hardens the schema -->
