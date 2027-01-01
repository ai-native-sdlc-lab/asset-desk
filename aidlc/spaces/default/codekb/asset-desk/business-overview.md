# Business Overview

## Business Context

asset-desk는 회사가 가진 비품(예: 노트북)을 직원이 빌리고 돌려주는 과정을 관리하는 사내 웹 앱이다(`README.md:3`). 누가 무엇을 언제까지 빌렸는지, 지금 몇 개가 남았는지, 기한을 넘겼는지를 한 화면에서 보여 준다.

## Users and Roles

| 역할 | 코드 값 | 할 수 있는 일 |
|---|---|---|
| 직원 | `member` | 비품 목록 보기, 대여 신청, 자기 대여 보기, 자기 대여 반납 |
| 관리자 | `manager` | 직원이 하는 일 전부, 비품 등록, 모든 대여 보기, 남의 신청 승인과 반려, 남의 대여 반납 처리 |

사용자는 서버 명령 `python -m app.manage create-user`로만 등록한다. 가입 화면, 사용자 목록, 비밀번호 변경 기능은 없다.

## Business Rules

업무 규칙의 원문은 `README.md:5-14`다. `.sdlc/requirements.toml`이 같은 문장을 `REQ-001`~`REQ-008`로 가리킨다.

| 규칙 | 요구사항 | 구현 위치 |
|---|---|---|
| 로그인은 8시간 유지 | REQ-001 | `backend/app/config.py:12`, `services.py:83-87` |
| 관리자만 비품 등록, 이름 1~100자에 중복 불가, 수량 1~1000 | REQ-002 | `services.py:102-109`, `schemas.py:11, 26-28`, `models.py:82` |
| 한 번에 1~5개, 반납 기한은 오늘부터 30일 이내 | REQ-003 | `services.py:125-129`, `config.py:13-14` |
| 신청과 승인 시점에 재고 확인. 승인 때 줄고 반납 때 돌아옴 | REQ-004 | `services.py:133-134, 159-167, 188-191` |
| 관리자만 승인과 반려. 자기 신청은 불가. 반려에는 사유 필요 | REQ-005 | `services.py:202-204, 215-220`, `schemas.py:12, 46-47` |
| 반납은 빌린 사람이나 관리자 | REQ-006 | `services.py:185-192, 207-212` |
| 직원은 자기 대여만, 관리자는 전부 봄 | REQ-007 | `services.py:115-119` |
| 기한 다음 날부터 연체. 날짜는 서울 시간 | REQ-008 | `services.py:48-49, 195-196`, `config.py:10` |

표의 `services.py`, `schemas.py`, `models.py`, `config.py`는 모두 `backend/app/` 아래에 있다.

## Business Transactions

| 거래 | 시작하는 사람 | 결과 |
|---|---|---|
| 로그인, 로그아웃 | 모두 | 8시간짜리 세션을 만들거나 지운다 |
| 비품 등록 | 관리자 | 비품과 보유 수량을 더한다 |
| 대여 신청 | 모두 | `requested` 대여가 생긴다. 재고는 아직 줄지 않는다 |
| 승인 | 본인이 아닌 관리자 | `approved`가 되고 재고가 준다 |
| 반려 | 본인이 아닌 관리자 | `rejected`가 되고 사유가 남는다 |
| 반납 | 빌린 사람, 관리자 | `returned`가 되고 재고가 돌아온다 |
| 대여 조회 | 모두 | 볼 수 있는 대여와 연체 여부를 보여 준다 |

거래가 컴포넌트 사이에서 어떻게 흐르는지는 `architecture.md`의 Interaction Diagrams에 있다.

## Loan Lifecycle

```mermaid
flowchart LR
    Start(["신청"]) --> Requested["requested<br/>승인 대기"]
    Requested -->|"승인"| Approved["approved<br/>대여 중"]
    Requested -->|"반려, 사유 필요"| Rejected["rejected<br/>반려"]
    Approved -->|"반납"| Returned["returned<br/>반납 완료"]
```

텍스트 대안: 신청하면 `requested`가 된다. 관리자가 승인하면 `approved`, 반려하면 `rejected`가 된다. `approved`에서 반납하면 `returned`가 된다. `rejected`와 `returned`에서는 더 움직이지 않는다. 신청을 취소하는 길은 없다.

연체는 상태가 아니다. `approved`인 대여의 반납 기한이 서울 날짜로 오늘보다 앞이면 연체로 계산한다.

## Domain Glossary

| 용어 | 뜻 |
|---|---|
| 비품(Item) | 이름과 보유 수량으로 관리하는 물건. 낱개를 구분하지 않는다 |
| 보유 수량(`total_quantity`) | 회사가 가진 전체 개수 |
| 대여 중 수량(`on_loan`) | 승인되고 아직 반납되지 않은 개수 |
| 대여 가능(`available`) | `total_quantity - on_loan` |
| 대여(Loan) | 한 사람이 한 비품을 몇 개, 언제까지 빌리는지에 대한 신청과 그 뒤의 기록 |
| 반납 기한(`due_date`) | 반납해야 하는 마지막 날짜. 시각이 없는 날짜다 |
| 연체(`overdue`) | 기한 다음 날부터 반납할 때까지의 상태. 저장하지 않고 계산한다 |
| 업무 날짜 | `Asia/Seoul` 기준의 오늘 |

## Observations for Loan Due-Date Extension

아래는 현재 코드와 문서에서 확인한 사실과 정해지지 않은 점이다. 요구사항이 아니다.

- 반납 기한을 바꾸는 거래는 지금 없다. 기한을 늘리려면 반납하고 다시 신청해서 승인받는 수밖에 없다.
- 30일 한도는 신청하는 날을 기준으로 한다. 승인일이나 이미 빌린 기간과는 관계가 없다. 기한을 나중에 바꿀 때의 한도와 기준일은 어디에도 적혀 있지 않다.
- 정해지지 않은 점
  - 누가 연장하는가(빌린 사람, 관리자, 또는 관리자의 승인을 거쳐서)
  - 어떤 상태에서 가능한가(`approved`만인지, `requested`도 되는지)
  - 연체된 대여도 연장할 수 있는가
  - 횟수와 총 기간에 한도가 있는가
  - 연장한 기록을 남겨야 하는가
- 재고는 날짜를 고려하지 않는다. 미래 날짜의 예약 개념이 없어서 한 대여의 기한이 길어져도 코드가 충돌을 알아낼 자료는 없다. 다만 같은 비품을 기다리는 `requested` 신청은 있을 수 있다.
