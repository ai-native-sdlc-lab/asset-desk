<!-- INVARIANT: examples are single-line HTML comments so a fresh template parses to total=0 (MEMORY_EMPTY). Do NOT un-comment or split across lines. t100 guards this. -->
> This file is kept up to date automatically while the stage runs.

## Interpretations
<!-- example: 2026-05-29T10:14:32Z — chose REST over GraphQL; the consuming team only needs CRUD, revisit if subscriptions land -->
- 2027-01-01T05:44:20Z — `Methodology`의 초안을 `tdd`로 적었다; 저장소 기록이 아니라 `team.md`에 이미 있는 "Test-first habits" 규칙이 근거다. 비워 두면 코드 생성이 `org.md`의 `test-after`를 따르게 되어 그 규칙과 어긋난다.
- 2027-01-01T05:44:20Z — `Integration branch`를 `main`으로 적었다; PR 2개가 모두 `main`으로 들어갔고 다른 통합 브랜치는 없다. AI-DLC 기록은 아직 커밋되지 않았지만 `feature/loan-extension`도 `main`으로 병합될 브랜치로 보았다.
- 2027-01-01T06:02:03Z — 이번 기능에 대한 답(Q2, Q3, Q6)을 팀의 관행으로 넓혀 적었다; `team.md`는 다음 작업에도 쓰이기 때문이다. 사람이 승인할 때 이 확대가 맞는지 볼 수 있도록 `evidence.md`의 추론에 적어 두었다.

## Deviations
<!-- example: 2026-05-29T10:14:32Z — skipped the optional caching layer the stage prose suggested; the dataset is small enough that it adds risk -->

## Tradeoffs
<!-- example: 2026-05-29T10:14:32Z — picked TDD over BDD this run; the team is unit-first and the domain is well-understood -->
- 2027-01-01T05:44:20Z — 게이트의 동작은 정책 파일에 적힌 값까지만 확인했다; 판정 코드는 외부 저장소에 있어 읽지 않았다. 그 대신 민감 경로에 필요한 승인과 작업 항목의 `kind` 값은 불확실한 점으로 남겼다.

## Open questions
<!-- example: 2026-05-29T10:14:32Z — confirm the retention window with compliance before the next stage hardens the schema -->
- 2027-01-01T05:44:20Z — 구현용 작업 브랜치를 어디에 합칠지 정해야 한다; `org.md`의 기본값은 `main`에 squash하는 것인데, 이 저장소의 `main`에는 게이트와 승인을 거친 PR만 들어간다. 기능 브랜치에 모은 뒤 PR 하나로 올리는 안을 초안에 적었다.
- 2027-01-01T05:44:20Z — 데이터를 지켜야 하는 DB가 있는지 물어야 한다; 작업 폴더에는 DB 파일이 없지만 `*.db`가 git에서 빠지므로 다른 곳은 알 수 없다. 연장 기록을 어디에 저장할지가 이 답에 달려 있다.
- 2027-01-01T06:02:03Z — 구현용 작업 브랜치를 기능 브랜치에 합치는 방식은 묻지 않았다; `org.md`의 기본값은 squash이고 팀이 고른 병합 커밋은 `main`에 합치는 PR에 대한 답이다. worktree를 쓰게 되면 그때 확인하고, 시작점과 병합 대상에 `main` 대신 기능 브랜치를 넘겨야 한다.
