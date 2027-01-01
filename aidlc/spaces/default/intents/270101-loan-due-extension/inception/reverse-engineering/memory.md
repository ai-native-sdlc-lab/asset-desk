<!-- INVARIANT: examples are single-line HTML comments so a fresh template parses to total=0 (MEMORY_EMPTY). Do NOT un-comment or split across lines. t100 guards this. -->
> This file is kept up to date automatically while the stage runs.

## Interpretations
<!-- example: 2026-05-29T10:14:32Z — chose REST over GraphQL; the consuming team only needs CRUD, revisit if subscriptions land -->
- 2027-01-01T04:55:23Z — 잠금 파일 두 개를 `shallow`에 두고도 `kind: full`로 기록했다; 사람이 쓴 파일은 모두 끝까지 읽었고 잠금 파일은 도구가 만든 것이라 버전과 의존 관계만 확인했다. 분석 경로는 `./` 하나이며 검사 도구가 VALID로 판정했다.
- 2027-01-01T04:55:23Z — 기한 연장과 관련된 사실은 각 문서의 "Observations for Loan Due-Date Extension"에 모으고 설계는 하지 않았다; 정해지지 않은 점은 질문으로만 적었다. 요구사항 단계가 사람에게 물어 정할 일이기 때문이다.

## Deviations
<!-- example: 2026-05-29T10:14:32Z — skipped the optional caching layer the stage prose suggested; the dataset is small enough that it adds risk -->

## Tradeoffs
<!-- example: 2026-05-29T10:14:32Z — picked TDD over BDD this run; the team is unit-first and the domain is well-understood -->
- 2027-01-01T04:55:23Z — 테스트를 실행하지 않고 소스만 읽어 품질을 평가했다; 지시에 따른 것이며 그 대신 통과 여부와 커버리지 수치는 문서에 없다. 기준선은 코드를 바꾸기 전에 따로 재야 한다.

## Open questions
<!-- example: 2026-05-29T10:14:32Z — confirm the retention window with compliance before the next stage hardens the schema -->
- 2027-01-01T04:55:23Z — 연장의 업무 규칙이 어디에도 없다; 누가 연장하는지, 어떤 상태와 연체 여부에서 가능한지, 횟수와 총 기간의 한도와 기준일이 무엇인지 README와 코드에서 찾지 못했다. 현재 30일 한도는 신청일 기준으로만 정의되어 있다.
- 2027-01-01T04:55:23Z — 기존 DB를 유지해야 하는지 확인이 필요하다; 마이그레이션 도구가 없고 `create_all`은 이미 있는 테이블을 바꾸지 않는다. 연장 횟수나 이력을 `loans`의 새 열로 남기면 기존 DB 파일에서 대여 조회가 실패한다.
- 2027-01-01T04:55:23Z — 병합 게이트가 민감 경로와 분류되지 않은 파일을 어떻게 다루는지 확인하지 못했다; 판정 코드는 외부 저장소에 있고 이 저장소에는 정책 값만 있다. 대여 규칙이 있는 `services.py`와 `main.py`는 민감 경로다.
