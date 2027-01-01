# 요구사항이 모두 만들어졌는지

**판정: 통과하지 못함.** 추적 도구가 `NFR7`을 만든 파일을 찾지 못했다. 나머지 51개는 모두 이어져 있다.

작업 단위는 `u1-loan-extension` 하나다. 다른 단위로 넘긴 항목은 없다.

## 빠진 것

| ID | 내용 | 판단 |
|---|---|---|
| NFR7 | 기존 검사를 모두 통과하고 커버리지 기준을 지킨다 | 기능이 아니라 검사 기준이라서 이것을 만드는 파일이 없다. 전체 검사와 게이트로 확인하며 결과는 `build-and-test-summary.md`의 NFR7.1~NFR7.3에 있다 |

## 요구사항

| ID | 이어진 곳 |
|---|---|
| FR1.1, FR1.3, FR4.1, FR4.3, NFR6 | AC1.1.1~AC1.1.5 |
| FR1.2, FR1.4 | AC1.2.1~AC1.2.4 |
| FR2.1, FR2.2, FR4.2 | AC2.2.1~AC2.2.4 |
| FR2.3, FR2.4 | AC2.1.1~AC2.1.6 |
| FR2.5 | AC1.2.1~AC1.2.4, AC2.1.1~AC2.1.6 |
| FR2.6, FR4.4 | AC2.3.1~AC2.3.3 |
| FR3.1, FR3.2 | AC3.1.1~AC3.1.4 |
| NFR1 | NFR1.1~NFR1.3 |
| NFR2 | NFR2.1, NFR2.2 |
| NFR3 | NFR3.1, NFR3.2 |
| NFR4 | NFR4.1~NFR4.4 |
| NFR5 | NFR5.1 |

## 인수 조건

| ID | 확인하는 파일 |
|---|---|
| AC1.1.1, AC1.1.4, AC1.2.1~AC1.2.4, AC1.3.1~AC1.3.3 | `backend/tests/test_extensions.py` |
| AC2.1.1~AC2.1.6, AC2.2.1~AC2.2.3, AC2.3.1, AC2.3.3, AC3.1.1~AC3.1.4 | `backend/tests/test_extensions.py` |
| AC1.1.2, AC1.1.3, AC1.1.5, AC2.2.4, AC2.3.2 | `frontend/src/App.test.tsx` (Node의 happy-dom에서 돈다) |
