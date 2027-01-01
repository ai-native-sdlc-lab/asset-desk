# NFR Requirements Questions

권한, 응답, 테스트의 기준은 `requirements.md`에서 정해졌다. 남은 것은 같은 실수를 막는 검사 규칙(NFR2)이 어디까지 찾아야 하는지다.

## Q1. [아키텍트] 검사 규칙이 찾는 범위

같은 실수를 찾는 검사 규칙은 어디까지 걸러야 하나요? 한번 넣은 규칙은 앞으로 모든 PR에서 돌고, 걸린 곳이 있으면 병합이 막힙니다.

A. 대여 번호를 받는 업무 규칙 함수(`services.py`) 가운데 누구의 대여인지 확인하지 않는 것을 모두 찾는다. 함수 이름이 달라도 걸린다. 앞으로 대여 번호를 받는 함수를 더할 때마다 확인하는 코드를 반드시 넣어야 한다
B. 이번에 고친 연장 기록 조회만 지킨다. 다른 함수를 막을 일은 없지만, 새 함수가 같은 실수를 해도 찾지 못한다
X. Other (please specify)

[Answer]: A

## Consolidated Summary Confirmation

- 검사 규칙은 `services.py`에서 대여 번호를 받는 함수가 누구의 대여인지 확인하지 않으면 함수 이름과 관계없이 찾는다. 고치기 전 코드에서는 연장 기록 조회가 걸리고, 고친 코드에서는 아무것도 걸리지 않는다.
- 새 거절 테스트는 고치기 전 코드에서 실패하고 고친 코드에서 통과한다. 지금 있는 테스트는 그대로 모두 통과한다.
- 응답 시간, 처리량, 가용성, 로그에는 새 목표를 두지 않는다. 배포 환경과 실제 사용량이 없고 이번 변경으로 달라지는 것도 없다.
- 새 라이브러리와 도구를 더하지 않는다.

Does this all look correct before I generate the artifact?

- Looks correct
- Request changes

[Answer]: Looks correct
