# Inception 마무리 점검

**결과: 통과.** 빠진 항목, 갈 곳 없는 연결, 잘못된 대상이 없다.

`user-stories`, `domain-design`, `units-generation`의 `traceability.json`을 모아 확인했다. Contract Design은 작업 단위가 하나이고 밖에 공개하는 API가 없어 건너뛰었다.

## 요구사항에서 스토리로

| 요구사항 | 상태 | 스토리 또는 다룰 단계 |
|---|---|---|
| FR1.1 | OK | US1.1 |
| FR1.2 | OK | US1.2 |
| FR1.3 | OK | US1.1 |
| FR1.4 | OK | US1.2 |
| FR2.1 | OK | US2.2 |
| FR2.2 | OK | US2.2 |
| FR2.3 | OK | US2.1 |
| FR2.4 | OK | US2.1 |
| FR2.5 | OK | US1.2, US2.1 |
| FR2.6 | OK | US2.3 |
| FR3.1 | OK | US3.1 |
| FR3.2 | OK | US3.1 |
| FR4.1 | OK | US1.1 |
| FR4.2 | OK | US2.2 |
| FR4.3 | OK | US1.1 |
| FR4.4 | OK | US2.3 |
| NFR1 | OK | US2.1, US2.2 |
| NFR2 | OK | US3.1 |
| NFR3 | OK | US1.3 |
| NFR4 | OK | US2.1 |
| NFR5 | Deferred | nfr-requirements |
| NFR6 | OK | US1.1 |
| NFR7 | Deferred | build-and-test |

## 스토리에서 컴포넌트와 작업 단위로

| 스토리 | 컴포넌트와 데이터 | 작업 단위 |
|---|---|---|
| US1.1 | Loans, WebApp | U1 |
| US1.2 | Loans, WebApp | U1 |
| US1.3 | Loans, LoanExtension | U1 |
| US2.1 | Loans, LoanExtension, WebApp | U1 |
| US2.2 | Loans, WebApp | U1 |
| US2.3 | Loans, WebApp | U1 |
| US3.1 | Loans, LoanExtension | U1 |

## 구현에서 이어서 챙길 것

승인하면서 받아들인 지적 가운데 기능 설계에서 정하기로 한 것이다.

- 겹친 요청에서 진 쪽에 보일 문장, 거절 이유의 순서와 응답 코드
- "한 번만 연장할 수 있습니다" 안내의 위치와 확인 조건
- 화면 조건 UX1~UX6과 거절 문장을 테스트로 잇기
- 연장 횟수를 늘릴 때 기존 DB의 인덱스를 직접 지워야 한다는 점
