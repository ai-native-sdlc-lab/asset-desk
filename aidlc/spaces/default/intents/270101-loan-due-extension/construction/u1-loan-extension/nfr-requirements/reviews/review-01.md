## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2027-01-01T06:44:30Z
**Iteration:** 1
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Major | aidlc/spaces/default/intents/270101-loan-due-extension/construction/u1-loan-extension/nfr-requirements/test-pro-testability-requirements.md > NFR7.2, Coverage Targets | 기준은 변경한 줄 80%, 변경한 분기 70%, 전체 하락 1.0뿐인데 이를 재는 방법이 없다. 확인 명령(`pytest -q`, `npm test`)은 커버리지를 재지 않는다. "전체 하락"은 코드를 바꾸기 전의 값이 있어야 계산하는데 그 값을 먼저 재라는 요구가 없다. 빌드 단계의 커버리지 점검은 `line_pct`, `branch_pct`를 목표와 비교하며, 목표를 적지 않으면 80, 70을 쓴다. 이 값이 전체 비율인지 변경분 비율인지 문서에 없다. 기능 작업의 기본 하한인 전체 줄 80%를 적용할지도 적혀 있지 않다. 이대로면 NFR7.2를 지켰는지 판정할 수 없거나 서로 다른 숫자끼리 비교하게 된다. | 코드를 바꾸기 전에 서버와 화면의 전체 커버리지 기준값을 재도록 적는다(`.sdlc/policy.toml`의 `coverage run --branch --source=app`, `vitest --coverage` 옵션을 쓸 수 있다). 변경한 줄과 분기의 비율을 무엇으로 계산할지 정한다. 전체 줄, 분기 목표를 둘지 두지 않을지와 요약 파일의 `line_pct`, `branch_pct`에 무엇을 넣을지 적는다. | New |
| R-02 | Minor | aidlc/spaces/default/intents/270101-loan-due-extension/construction/u1-loan-extension/nfr-requirements/reliability-requirements.md > NFR2.1, NFR2.2 | "그 밖의 실패는 500"을 어떤 실패로 시험할지 정하지 않았다. 지금의 `_commit_unique`(`backend/app/services.py`)는 모든 `IntegrityError`를 409로 바꾼다. 연장이 같은 방식을 따르면 외래 키나 다른 제약의 실패도 "이미 연장한 대여"로 알리는데, 중복이 아닌 오류를 `IntegrityError`가 아닌 것으로만 시험하면 통과한다. 또 `backend/tests/conftest.py`의 `TestClient`는 처리되지 않은 예외를 그대로 다시 던지므로 지금 설정으로는 500 응답을 확인할 수 없다. | 합격 기준에 "연장 기록의 중복이 아닌 DB 제약 실패도 409가 아니라 500이고 기한이 그대로다"를 더한다. 실패를 일으키는 방법(예: 시험용 DB의 트리거)과 500을 확인하는 설정(`raise_server_exceptions=False`)을 적는다. | New |
| R-03 | Minor | aidlc/spaces/default/intents/270101-loan-due-extension/construction/u1-loan-extension/nfr-requirements/test-pro-testability-requirements.md > 언제 돌려도 같은 결과가 나오게 하는 방법 (NFR1.2) | 검사와 저장 사이에 다른 요청을 끼워 넣어 확인한다고 했지만 끼워 넣을 지점이 정해지지 않았다. 팀 규칙은 서버 테스트에서 가짜로 바꾸는 것을 시계뿐으로 한다. 개발자는 내부 함수를 바꿔치기할지, 시험용 연결 지점을 제품 코드에 만들지 스스로 골라야 한다. | 허용하는 방법 하나를 정해 적는다. 예를 들어 테스트에서 SQLAlchemy 엔진의 실행 전 이벤트에 걸어, 대여를 바꾸는 문장 직전에 반납 요청을 보낸다. 제품 코드는 바꾸지 않는다. | New |
| R-04 | Minor | aidlc/spaces/default/intents/270101-loan-due-extension/construction/u1-loan-extension/nfr-requirements/tech-stack-decisions.md > 알아 둘 점 | 범위 밖 날짜가 실제로 막히는지는 브라우저에서 확인한다고 했지만(`rules.md`의 BR6.2), 어떤 합격 기준에도 ID가 없고 누가 언제 확인해 어디에 남기는지 없다. 자동 테스트로는 잡히지 않아 확인 없이 끝날 수 있다. happy-dom이 날짜의 최소, 최대를 검사하지 않는다는 설명은 설치된 코드와 맞는다. | 수동 확인 항목으로 ID와 절차(범위 밖 날짜를 직접 입력하고 엔터를 눌러 요청이 나가지 않는지), 확인한 결과를 남길 곳(PR 설명이나 작업 항목)을 적는다. | New |

### Validation Tool Results

이 단계에는 지정된 검증 도구가 없다. 테스트와 빌드는 실행하지 않았다. 코드와 대조한 결과, 기존 테스트 수(서버 37개, 화면 7개)는 맞고 `traceability.json`의 대상 ID는 모두 산출물에 있다.

### Summary

요구사항은 기존 구조 위에서 구현할 수 있고, 추적 관계와 현재 코드에 대한 설명에서 어긋난 곳은 찾지 못했다. 승인 전에 볼 것은 커버리지 기준을 실제로 어떻게 재고 판정할지이며, 특히 기준값은 코드를 바꾸기 전에 재야 한다.
