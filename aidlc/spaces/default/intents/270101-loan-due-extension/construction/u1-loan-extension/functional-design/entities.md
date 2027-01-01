# 데이터: 대여 기한 연장

`components.md`의 `Loans`가 맡는 데이터다. 새로 생기는 것은 `LoanExtension` 하나이고, 이미 있는 데이터의 모양은 바꾸지 않는다(`requirements.md`의 NFR3).

```yaml
entities:
  - name: LoanExtension
    status: new
    description: 대여의 반납 기한을 연장한 기록. 만든 뒤에는 바꾸거나 지우지 않는다
    attributes:
      - name: id
        type: integer
        required: true
        unique: true
      - name: loan_id
        type: integer
        required: true
        unique: true
        references: Loan.id
        constraint: 대여 하나에 기록은 하나뿐이다
      - name: previous_due_date
        type: date
        required: true
        constraint: 연장하기 직전의 반납 기한
      - name: new_due_date
        type: date
        required: true
        constraint: previous_due_date보다 늦다
      - name: extended_by_id
        type: integer
        required: true
        references: User.id
        constraint: 연장을 요청한 사람. 관리자가 대신 연장하면 그 관리자다
      - name: extended_at
        type: datetime
        required: true
        constraint: 연장을 요청받은 시각. UTC로 저장한다
    relationships:
      - to: Loan
        cardinality: 0..1 to 1
        direction: 기록이 대여를 가리킨다
      - to: User
        cardinality: many to 1
        direction: 기록이 연장한 사람을 가리킨다

  - name: Loan
    status: existing
    description: 대여 한 건. 저장하는 항목은 바뀌지 않는다
    attributes:
      - name: id
        type: integer
        required: true
        unique: true
      - name: borrower_id
        type: integer
        required: true
        references: User.id
      - name: status
        type: enum
        required: true
        allowed: [requested, approved, rejected, returned]
        constraint: 연장해도 approved 그대로다
      - name: due_date
        type: date
        required: true
        constraint: 지금의 반납 기한. 연장하면 새 기한으로 바뀐다
    derived:
      - name: overdue
        type: boolean
        rule: 대여 중이고 due_date가 오늘(서울)보다 앞이다. 지금 있는 계산 그대로다
      - name: extended
        type: boolean
        rule: 이 대여의 LoanExtension이 있다
    constraints:
      - LoanExtension이 있으면 due_date와 new_due_date가 같다

  - name: User
    status: existing
    description: 연장 기록이 가리키기만 한다. 바뀌지 않는다
    attributes:
      - name: id
        type: integer
        required: true
        unique: true
```

## 요약

- **LoanExtension**(새로 생김): 이전 기한, 새 기한, 연장한 사람, 연장한 시각. 대여 하나에 많아야 하나다.
- **Loan**(그대로): 지금 기한은 계속 `due_date`에 있다. 연장 여부는 저장하지 않고 기록이 있는지로 안다.

`Loan`의 나머지 항목(비품, 수량, 승인과 반납 기록)은 연장과 관계가 없어 적지 않았다.

새 기한은 `Loan.due_date`와 `LoanExtension.new_due_date` 두 곳에 있다. 화면과 연체 계산은 `Loan.due_date`만 본다. 연장 뒤에 기한을 바꾸는 기능이 없고 둘을 함께 저장하므로 어긋나지 않는다.
