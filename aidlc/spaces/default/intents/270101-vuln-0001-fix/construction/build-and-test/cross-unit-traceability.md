# 요구사항이 모두 만들어졌는지

**도구의 판정: 통과하지 못함(NFR1, NFR2). 실제로 빠진 요구사항은 없다.**

추적 도구는 코드 생성 단계의 기록만 읽는다. 그 기록에는 NFR1.2와 NFR2.1~NFR2.3이 "다음 단계에서 한다"로 적혀 있고, 승인된 계획대로 이 단계에서 마쳤다. 코드 생성의 기록은 이미 검토와 승인이 끝나 고치지 않았다.

작업 단위를 나누지 않았고, 다른 단위로 넘긴 항목도 없다.

## 도구가 비었다고 알린 것

| ID | 내용 | 마친 곳 | 확인 |
|---|---|---|---|
| NFR1.2 | 결함 기록에서 재현 테스트를 찾을 수 있다 | `.sdlc/defects/VULN-0001.toml` | 게이트 G9가 이 기록을 읽어 테스트를 돌렸다 |
| NFR2.1 | 확인하지 않는 함수를 이름과 상관없이 찾는 규칙 | `.sdlc/rules/vuln-0001.yaml` | 이름이 다른 함수로 시험 |
| NFR2.2 | 요청한 사람을 받기만 하는 함수도 찾는다 | `.sdlc/rules/vuln-0001.yaml` | 그런 함수로 시험 |
| NFR2.3 | 고치기 전 코드만 가리킨다 | `.sdlc/rules/vuln-0001.yaml` | 고치기 전과 뒤의 코드로 시험, 게이트 G10 |

## 요구사항

| ID | 만든 단계 | 파일 | 판정 |
|---|---|---|---|
| FR1.1, FR1.2, FR1.3 | code-generation | `backend/app/services.py` | 통과 |
| FR2.1, FR2.2, FR2.3 | code-generation | `backend/tests/test_extensions.py`(있던 동작을 확인) | 통과 |
| FR3.1 | code-generation | `README.md` | 통과 |
| NFR1 | code-generation(NFR1.1), build-and-test(NFR1.2) | `backend/tests/test_extensions.py`, `.sdlc/defects/VULN-0001.toml` | 통과 |
| NFR2 | build-and-test | `.sdlc/rules/vuln-0001.yaml` | 통과 |
| NFR3 | code-generation(NFR3.1, NFR3.2), build-and-test(NFR3.3, NFR3.4) | 전체 검사와 게이트. 만드는 파일은 없다 | 통과 |
