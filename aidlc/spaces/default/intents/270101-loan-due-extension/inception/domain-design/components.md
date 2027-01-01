# 컴포넌트: 대여 기한 연장

새 컴포넌트는 없다. `Loans`가 연장 규칙과 연장 기록(`LoanExtension`)을 더 맡고, `WebApp`이 연장 입력과 표시를 더한다. `Accounts`와 `Items`는 그대로다. `Loans`는 `requirements.md`의 FR1~FR3과 NFR1~NFR5를, `WebApp`은 FR4와 NFR6을 맡는다.

지금 코드는 HTTP, 업무 규칙, 데이터의 층으로 파일이 나뉘어 있다(`component-inventory.md`). 여기서는 같은 코드를 맡은 일에 따라 묶었다. 파일을 옮기자는 뜻이 아니다.

## 컴포넌트 목록

```yaml
components:
  - name: Accounts
    summary: 사용자와 로그인 세션을 맡는다
    behaviour: >
      로그인은 8시간 유지된다. 토큰은 해시만 저장한다. 요청한 사람과 역할(직원, 관리자)을 알려 준다.
      이번에 바뀌지 않는다.
    responsibilities:
      - 로그인과 로그아웃
      - 토큰으로 사용자 찾기
      - 사용자 등록 명령
    depends_on: []
    dependents:
      - component: Items
        interaction: 비품을 등록하는 사람이 관리자인지 확인한다
      - component: Loans
        interaction: 요청한 사람과 역할을 알아낸다
      - component: WebApp
        interaction: 로그인하고 로그아웃한다
    external_dependencies:
      - name: SQLite 또는 DATABASE_URL의 DB
        kind: database
        purpose: 사용자와 세션 저장
    entities:
      - name: User
        identifier: id
        attributes: [username, password_hash, role]
      - name: LoginSession
        identifier: token_hash
        attributes: [user_id, expires_at]

  - name: Items
    summary: 비품과 수량을 맡는다
    behaviour: >
      관리자만 비품을 등록한다. 대여 중인 수량은 보유 수량을 넘지 않는다.
      이번에 바뀌지 않는다. 연장은 수량을 건드리지 않는다.
    responsibilities:
      - 비품 등록과 목록
      - 대여 가능 수량 계산
    depends_on:
      - component: Accounts
        interaction: 비품을 등록하는 사람이 관리자인지 확인한다
        style: sync
    dependents:
      - component: Loans
        interaction: 신청과 승인 때 남은 수량을 확인하고, 승인과 반납 때 대여 중 수량을 바꾼다
      - component: WebApp
        interaction: 비품 목록을 읽고 비품을 등록한다
    external_dependencies:
      - name: SQLite 또는 DATABASE_URL의 DB
        kind: database
        purpose: 비품 저장
    entities:
      - name: Item
        identifier: id
        attributes: [name, total_quantity, on_loan]

  - name: Loans
    summary: 대여의 신청부터 반납까지와 기한 연장을 맡는다
    behaviour: >
      지금 있는 일: 신청, 승인, 반려, 반납, 조회, 연체 계산.
      새로 맡는 일: 기한 연장. 볼 수 있는 대여만 연장할 수 있다(직원은 자기 것, 관리자는 전부).
      대여 중이고, 연체되지 않았고, 연장한 적이 없어야 한다. 새 기한은 지금 기한보다 늦고
      서울 날짜로 오늘부터 30일 이내여야 한다. 승인 없이 바로 적용하고 기한만 바꾼다.
      기한 변경과 연장 기록은 함께 저장되거나 함께 저장되지 않는다.
      같은 대여를 동시에 연장하면 하나만 성공한다. 반납이 끝난 대여의 기한은 바뀌지 않는다.
      거절하면 아무것도 바꾸지 않고 이유를 한국어로 알린다.
    responsibilities:
      - 대여의 상태와 기한을 바꾸는 모든 규칙
      - 대여를 볼 수 있는 사람과 바꿀 수 있는 사람의 판단
      - 연장 기록 저장
      - 대여를 조회할 때 연체 여부와 연장 여부를 함께 알려 주기
    depends_on:
      - component: Accounts
        interaction: 요청한 사람과 역할을 알아낸다
        style: sync
      - component: Items
        interaction: 신청과 승인 때 남은 수량을 확인하고, 승인과 반납 때 대여 중 수량을 바꾼다
        style: sync
    dependents:
      - component: WebApp
        interaction: 대여를 조회하고 신청, 승인, 반려, 반납, 연장을 요청한다
    external_dependencies:
      - name: SQLite 또는 DATABASE_URL의 DB
        kind: database
        purpose: 대여와 연장 기록 저장
    entities:
      - name: Loan
        identifier: id
        attributes: [item_id, borrower_id, quantity, due_date, status, requested_at, decided_by_id, decided_at, reject_reason, returned_at]
        references:
          - entity: Item
            owned_by: Items
            relationship: 대여 하나는 비품 하나를 빌린다
          - entity: User
            owned_by: Accounts
            relationship: 대여마다 빌린 사람이 있고, 처리되면 승인이나 반려한 사람이 있다
      - name: LoanExtension
        identifier: id
        attributes: [loan_id, previous_due_date, new_due_date, extended_by_id, extended_at]
        references:
          - entity: User
            owned_by: Accounts
            relationship: 연장 기록마다 연장한 사람이 있다

  - name: WebApp
    summary: 직원과 관리자가 쓰는 브라우저 화면
    behaviour: >
      규칙을 판단하지 않는다. 할 수 없는 동작은 감추고, 서버가 거절하면 이유를 보인다.
      새로 맡는 일: 연장할 수 있는 대여에 새 반납 기한 입력과 연장 버튼을 보이고,
      연장한 대여에 "(연장함)"을 보인다.
    responsibilities:
      - 로그인, 비품, 대여 신청, 대여 내역 화면
      - 연장 입력, 고를 수 있는 날짜 범위, "(연장함)" 표시
    depends_on:
      - component: Accounts
        interaction: 로그인하고 로그아웃한다
        style: sync
      - component: Items
        interaction: 비품 목록을 읽고 비품을 등록한다
        style: sync
      - component: Loans
        interaction: 대여를 조회하고 신청, 승인, 반려, 반납, 연장을 요청한다
        style: sync
    dependents: []
    entities: []
```

## Component Diagram

```mermaid
flowchart TB
    WebApp["WebApp<br/>연장 입력과 표시 추가"] -->|"대여 조회, 신청, 승인, 반려, 반납, 연장"| Loans["Loans<br/>연장 규칙과 기록 추가"]
    WebApp -->|"비품 목록, 등록"| Items["Items"]
    WebApp -->|"로그인, 로그아웃"| Accounts["Accounts"]
    Loans -->|"남은 수량 확인과 변경"| Items
    Loans -->|"요청한 사람과 역할"| Accounts
    Items -->|"관리자 확인"| Accounts
```

텍스트 대안: `WebApp`은 `Loans`, `Items`, `Accounts`를 부른다. `Loans`는 `Items`와 `Accounts`를, `Items`는 `Accounts`를 부른다. 순환은 없다. 새로 생기는 연결도 없고, `WebApp`이 `Loans`에 보내는 요청에 연장이 더해진다.

## Component Summary

| Component | Purpose | Depends On | Dependents | Entities Owned |
|---|---|---|---|---|
| Accounts | 사용자와 로그인 세션 | 없음 | Items, Loans, WebApp | User, LoginSession |
| Items | 비품과 수량 | Accounts | Loans, WebApp | Item |
| Loans | 대여와 기한 연장 | Accounts, Items | WebApp | Loan, LoanExtension |
| WebApp | 브라우저 화면 | Accounts, Items, Loans | 없음 | 없음 |

## 코드에서의 위치

| Component | 코드 | 이번에 바뀌나 |
|---|---|---|
| Accounts | `backend/app/services.py`의 사용자와 로그인 부분, `security.py`, `manage.py` | 아니오 |
| Items | `services.py`의 비품 부분 | 아니오 |
| Loans | `services.py`의 대여 부분, `models.py`, `schemas.py`, `main.py`의 대여 요청 | 예 |
| WebApp | `frontend/src/`의 `LoanTable.tsx`, `Dashboard.tsx`, `api.ts` | 예 |

## Entity Ownership

| Entity | Owning Component | Identifier | Attributes | References |
|---|---|---|---|---|
| User | Accounts | id | username, password_hash, role | 없음 |
| LoginSession | Accounts | token_hash | user_id, expires_at | 없음 |
| Item | Items | id | name, total_quantity, on_loan | 없음 |
| Loan | Loans | id | item_id, borrower_id, quantity, due_date, status, requested_at, decided_by_id, decided_at, reject_reason, returned_at | Item, User |
| LoanExtension (새로 생김) | Loans | id | loan_id, previous_due_date, new_due_date, extended_by_id, extended_at | User |

`LoanExtension`은 같은 컴포넌트의 `Loan`에 딸린다. 대여 하나에 많아야 하나다.

## External Dependencies

| Component | Dependency | Kind | Purpose |
|---|---|---|---|
| Accounts | SQLite 또는 `DATABASE_URL`의 DB | database | 사용자와 세션 저장 |
| Items | 같은 DB | database | 비품 저장 |
| Loans | 같은 DB | database | 대여와 연장 기록 저장 |

새로 생기는 외부 의존은 없다.

## Rationale

| Component | 따로 두는 이유 |
|---|---|
| Accounts | 누구인지 확인하는 일은 비품이나 대여와 다른 이유로 바뀐다 |
| Items | 비품은 대여가 없어도 존재하고 관리자만 바꾼다 |
| Loans | 상태, 기한, 연장 기록은 한 번에 함께 저장되어야 한다(NFR2) |
| WebApp | 브라우저에서 따로 돌고 HTTP로만 서버와 이어진다 |

연장을 따로 떼어 낼지는 아래처럼 비교했다.

- **A. `Loans`에 더한다**: 기한 변경과 기록이 한 컴포넌트 안에서 함께 저장된다. `Loans`가 조금 커진다. 나중에 떼어 내기 쉽다.
- **B. 연장 컴포넌트를 새로 만든다**: 연장 규칙이 따로 모인다. 그러나 `Loan`의 기한을 밖에서 바꾸게 되어 기한을 누가 책임지는지 흐려진다.
- **고른 것**: A. 연장 규칙은 대여의 상태와 기한 없이는 판단할 수 없다.

**Alternatives Rejected**: B. 까닭은 `decisions.md`의 ADR-001에 적었다.

지금 코드에서는 `Loans`가 `Items`의 `on_loan`을 직접 바꾼다. 승인과 재고 변경을 한 번에 저장하려는 것이고, 연장은 재고를 건드리지 않으므로 이번에 손대지 않는다.
