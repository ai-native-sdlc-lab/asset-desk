# 빌드와 테스트 요약

**PR을 올릴 준비가 됐다.** 기능은 의도대로 동작하고 테스트 91건, 브라우저 확인, 게이트가 모두 통과했다. 처음에 막힌 세 가지는 코드를 고치고(G3, G6) 사람이 정책을 바꿔(G1) 풀었다. 자세한 것은 `test-results.md`에 있다.

## 한 일

`code-generation-plan.md`와 `code-summary.md`의 결과를 묶어 빌드하고, `unit-test-instructions.md`의 명령과 게이트를 돌리고, 실제 Chrome에서 연장해 보았다.

| 종류 | 안내 | 결과 |
|---|---|---|
| 빌드 | `build-instructions.md` | 성공 |
| 통합, API, 경계값 | `integration-test-instructions.md`, `test-pro-api-contract-instructions.md`, `test-pro-edge-case-instructions.md` | 통과 |
| 커버리지 | `test-pro-branch-coverage-instructions.md` | 통과 |
| 브라우저 B1~B3 | `integration-test-instructions.md` | 통과 |
| 게이트 | `.sdlc/policy.toml` | 11개 모두 통과 |

성능과 보안 안내 문서는 따로 만들지 않았다. 테스트 전략이 Standard이고, 해당하는 요구사항(NFR4, NFR5)은 서버 테스트가 확인한다.

## 커버리지 기준

`test-pro-testability-requirements.md`와 `test-pro-test-harness-design.md`에서 정한 대로 변경한 줄 80%, 변경한 분기 70%, 전체 하락 1.0 이내다. 작업 단위가 하나라서 단위의 기준도 같다.

## Target Verification Matrix

출처의 파일은 모두 `u1-loan-extension` 아래에 있다. 테스트는 `test-pro-requirement-traceability-matrix.md`에 적었다.

| Target ID | Source | Expected | Actual | Evidence | Owning Stage | Verdict |
|---|---|---|---|---|---|---|
| NFR1.1 | `scalability-requirements.md` | 동시 연장은 하나만 성공 | 하나만 성공, 기록 하나 | 서버 테스트 | build-and-test | Met |
| NFR1.2 | `scalability-requirements.md` | 반납이 먼저 끝나면 기한 그대로 | 그대로 | 서버 테스트 | build-and-test | Met |
| NFR1.3 | `scalability-requirements.md` | 진 요청이 맞는 이유를 받음 | 받음 | 서버 테스트 | build-and-test | Met |
| NFR2.1 | `reliability-requirements.md` | 기록 저장이 실패하면 기한 그대로 | 그대로, 기록 없음 | 서버 테스트 | build-and-test | Met |
| NFR2.2 | `reliability-requirements.md` | 이미 있는 기록은 409, 그 밖은 500 | 409와 500 | 서버 테스트 | build-and-test | Met |
| NFR3.1 | `reliability-requirements.md` | 전에 만든 DB의 대여가 조회되고 연장됨 | 그렇다 | 서버 테스트 | build-and-test | Met |
| NFR3.2 | `reliability-requirements.md` | 다시 시작해도 남음 | 남는다 | 서버 테스트 | build-and-test | Met |
| NFR4.1 | `security-requirements.md` | 로그인하지 않으면 401 | 401 | 서버 테스트 | build-and-test | Met |
| NFR4.2 | `security-requirements.md` | 남의 대여와 없는 대여의 응답이 같음 | 같다 | 서버 테스트 | build-and-test | Met |
| NFR4.3 | `security-requirements.md` | 조건을 어긴 HTTP 요청을 모두 거절 | 모두 거절 | 서버 테스트 | build-and-test | Met |
| NFR4.4 | `security-requirements.md` | 응답에 `extended`만 더함 | 그렇다 | 서버 테스트 | build-and-test | Met |
| NFR5.1 | `performance-requirements.md` | 1건과 20건의 질의 횟수가 같음 | 같다 | 서버 테스트 | build-and-test | Met |
| NFR6.1 | `test-pro-testability-requirements.md` | 이름과 설명으로 찾음 | 찾는다 | 화면 테스트(Node의 happy-dom) | build-and-test | Met |
| NFR6.2 | `test-pro-testability-requirements.md` | 키보드만으로 연장 | 된다 | 화면 테스트(happy-dom), Chrome 159의 B3 | build-and-test | Met |
| NFR7.1 | `test-pro-testability-requirements.md` | 기존 테스트 44건을 지키고 통과 | 지금 테스트와 `main`의 테스트 44건이 모두 통과 | 게이트 G2, G3 | build-and-test | Met |
| NFR7.2 | `test-pro-testability-requirements.md` | 줄 80%, 분기 70%, 하락 1.0 이내 | 줄 100%, 분기 100%, 하락 없음 | 게이트 G4 | build-and-test | Met |
| NFR7.3 | `test-pro-testability-requirements.md` | `ruff`, `mypy`, `tsc` 오류 없음 | 없음 | 게이트 G2의 검사 | build-and-test | Met |
| B1 | `test-pro-test-harness-design.md` | 범위 밖의 날짜는 요청이 나가지 않음 | 나가지 않음 | Chrome 159, `test-results.md` | build-and-test | Met |
| B2 | `test-pro-test-harness-design.md` | 1024px에서 밀리지 않음 | 밀리지 않음 | Chrome 159, `test-results.md` | build-and-test | Met |
| B3 | `test-pro-test-harness-design.md` | 키보드만으로 연장됨 | 됨 | Chrome 159, `test-results.md` | build-and-test | Met |
| GATE | `.sdlc/policy.toml` | 막는 항목 없음 | 없음 | `test-results.md` | build-and-test | Met |
| CI | `code-generation-plan.md`의 Testing Contract | 병합 전에 CI에서 테스트 | the plan runs no CI Pipeline | 이미 있는 CI가 PR에서 게이트를 돌린다 | 없음 | N/A |

## 준비 상태

| 항목 | 상태 |
|---|---|
| 빌드 | 된다 |
| 테스트 | 통과 |
| 병합 | 아직 커밋하지 않았다. PR의 CI가 게이트를 다시 돌리고 사람이 승인해야 한다 |
| 배포 | 해당 없음. 배포하는 환경이 없고 `main`에 병합하면 끝난다 |

## 알려진 한계

- 화면과 서버를 함께 띄우는 확인은 자동이 아니다.
- 360px 화면에서는 연장 입력 때문에 직원의 표가 14px 가로로 밀린다.
- 추적 도구는 NFR7을 만든 파일을 찾지 못했다고 알린다. 검사 기준이라 만드는 파일이 없기 때문이다(`cross-unit-traceability.md`).
