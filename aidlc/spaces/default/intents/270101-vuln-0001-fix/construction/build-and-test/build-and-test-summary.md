# 빌드와 테스트 요약

**PR을 올릴 준비가 됐다.** VULN-0001은 막혔고, 테스트 100건과 병합 검사 11개가 모두 통과했다. 자세한 것은 `test-results.md`에 있다.

## 한 일

`code-generation-plan.md`와 `code-summary.md`의 결과를 빌드하고, `unit-test-instructions.md`의 명령과 전체 테스트를 돌렸다. 수정 내용을 모르는 쪽에게 재점검을 맡기고, 재발 방지 규칙을 만들고, 결함 기록을 닫았다.

| 종류 | 안내 | 결과 |
|---|---|---|
| 빌드 | `build-instructions.md` | 성공 |
| API, 경계값 | `test-pro-api-contract-instructions.md`, `test-pro-edge-case-instructions.md` | 통과 |
| 커버리지 | `test-pro-branch-coverage-instructions.md` | 통과 |
| 재점검 | `test-results.md` | 남은 결함 없음 |
| 게이트 | `.sdlc/policy.toml` | 11개 모두 통과 |

테스트 전략이 Minimal이라 통합, 성능, 보안 테스트의 안내 문서는 따로 만들지 않았다. 보안은 재현 테스트, 재점검, 검사 규칙으로 확인했다.

## 커버리지 기준

`test-pro-testability-requirements.md`에서 정한 대로 변경한 줄 80%, 변경한 분기 70%, 전체 하락 1.0 이내다. 작업 단위를 나누지 않아 단위별 기준은 없다.

## Target Verification Matrix

| Target ID | Source | Expected | Actual | Evidence | Owning Stage | Verdict |
|---|---|---|---|---|---|---|
| NFR1.1 | `security-requirements.md` | 재현 테스트가 고치기 전에 실패하고 고친 뒤 통과 | 고치기 전 200으로 실패, 고친 뒤 통과 | 게이트 G9 | build-and-test | Met |
| NFR1.2 | `security-requirements.md` | 결함 기록에 재현 테스트가 적힘 | 2개 적힘 | `.sdlc/defects/VULN-0001.toml` | build-and-test | Met |
| NFR2.1 | `security-requirements.md` | 확인하지 않는 함수를 이름과 상관없이 찾음 | 이름이 다른 함수 2개를 찾음 | `test-results.md`의 "재발 방지 규칙" | build-and-test | Met |
| NFR2.2 | `security-requirements.md` | 요청한 사람을 받기만 하는 함수도 찾음 | 찾음 | 위와 같음 | build-and-test | Met |
| NFR2.3 | `security-requirements.md` | 고치기 전은 `get_extension`만, 고친 뒤는 0곳 | 1곳, 0곳 | 위와 같음, 게이트 G10 | build-and-test | Met |
| NFR3.1 | `reliability-requirements.md` | 있던 테스트 95건(서버 78, 화면 17)이 그대로 있고 통과 | 95건 통과, 고치거나 지운 테스트 없음 | 게이트 G2, G3 | build-and-test | Met |
| NFR3.2 | `reliability-requirements.md` | `models.py`와 `schemas.py`가 그대로 | 바뀌지 않음 | `git diff` | build-and-test | Met |
| NFR3.3 | `test-pro-testability-requirements.md` | `ruff`, `mypy`, `tsc` 오류 없음 | 없음 | `test-results.md` | build-and-test | Met |
| NFR3.4 | `test-pro-testability-requirements.md` | 변경한 줄 80%, 분기 70%, 하락 1.0 이내 | 줄 100%, 바뀐 분기 없음, 하락 없음 | 게이트 G4, 전체 테스트의 커버리지 | build-and-test | Met |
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

- 검사 규칙은 `services.py`에서 `loan_id`라는 이름으로 번호를 받는 함수만 본다.
- 재점검은 실제 서버와 프록시를 띄우지 않고 했다.
- 추적 도구는 NFR1과 NFR2가 비었다고 알린다. 실제로는 이 단계에서 마쳤다(`cross-unit-traceability.md`).
