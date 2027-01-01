# 업무 규칙: 대여 기한 연장

`requirements.md`의 FR1~FR4와 NFR1~NFR6에서 나온 규칙이다. BR1~BR5는 서버가, BR6은 화면이 지킨다.

```yaml
rules:
  - id: BR1.1
    statement: 로그인한 사용자만 연장을 요청할 수 있다
    category: authorization
    applies_to: 연장 요청
    trigger: 연장을 요청할 때
    logic: IF 로그인하지 않았거나 로그인이 끝났다 THEN 거절한다
    violation: 로그인이 필요하다고 알린다(401). 지금 있는 처리 그대로다
    source: NFR4

  - id: BR1.2
    statement: 직원은 자기 대여만, 관리자는 모든 대여를 연장할 수 있다
    category: authorization
    applies_to: Loan
    trigger: 연장을 요청할 때, 다른 규칙보다 먼저
    logic: IF 대여가 없거나 (요청한 사람이 관리자가 아니고 빌린 사람도 아니다) THEN 없는 대여로 답한다
    violation: 없는 대여와 남의 대여에 똑같이 "대여 내역을 찾을 수 없습니다"(404)
    source: FR1.1, FR1.2, FR1.4

  - id: BR2.1
    statement: 대여 중인 대여만 연장할 수 있다
    category: constraint
    applies_to: Loan.status
    trigger: 연장을 요청할 때
    logic: IF 상태가 승인 대기, 반려, 반납 완료다 THEN 거절한다
    violation: "\"대여 중인 비품만 연장할 수 있습니다\"(409)"
    source: FR2.1

  - id: BR2.2
    statement: 연체된 대여는 연장할 수 없다. 기한 당일까지는 연장할 수 있다
    category: constraint
    applies_to: Loan.due_date
    trigger: 연장을 요청할 때
    logic: IF 지금 기한이 오늘보다 앞이다 THEN 거절한다
    violation: "\"연체된 대여는 연장할 수 없습니다\"(409)"
    source: FR2.2

  - id: BR2.3
    statement: 한 대여는 한 번만 연장할 수 있다. 누가 연장했는지는 따지지 않는다
    category: constraint
    applies_to: LoanExtension
    trigger: 연장을 요청할 때
    logic: IF 이 대여의 연장 기록이 있다 THEN 거절한다
    violation: "\"이미 연장한 대여입니다. 연장은 한 번만 할 수 있습니다\"(409)"
    source: FR2.5

  - id: BR3.1
    statement: 새 반납 기한은 지금 기한보다 늦어야 한다
    category: validation
    applies_to: 새 반납 기한
    trigger: 연장을 요청할 때
    logic: IF 새 기한이 지금 기한과 같거나 앞이다 THEN 거절한다
    violation: "\"새 반납 기한은 지금 기한보다 늦어야 합니다\"(422)"
    source: FR2.3

  - id: BR3.2
    statement: 새 반납 기한은 연장하는 날부터 30일 이내여야 한다
    category: validation
    applies_to: 새 반납 기한
    trigger: 연장을 요청할 때
    logic: IF 새 기한이 오늘 + 30일보다 늦다 THEN 거절한다. 30일은 대여를 신청할 때의 한도와 같은 값을 쓴다
    violation: "\"새 반납 기한은 오늘부터 30일 이내여야 합니다\"(422)"
    source: FR2.4

  - id: BR3.3
    statement: 오늘은 요청을 받은 시각의 서울 날짜다
    category: calculation
    applies_to: BR2.2, BR3.2
    trigger: 날짜를 비교할 때
    logic: 요청을 받은 시각을 서울 날짜로 바꿔 쓴다. 한 요청 안에서는 같은 날짜를 쓴다
    violation: 없음
    source: FR2.2, FR2.4

  - id: BR4.1
    statement: 연장은 승인 없이 바로 적용하고 반납 기한만 바꾼다
    category: policy
    applies_to: Loan
    trigger: 모든 검사를 통과했을 때
    logic: 반납 기한을 새 기한으로 바꾼다. 상태, 수량, 비품의 대여 가능 수량은 그대로 둔다. 연체는 새 기한의 다음 날부터다
    violation: 없음
    source: FR1.3

  - id: BR4.2
    statement: 연장에 성공하면 기록을 남긴다
    category: policy
    applies_to: LoanExtension
    trigger: 반납 기한을 바꿀 때
    logic: 이전 기한, 새 기한, 요청한 사람, 요청을 받은 시각을 저장한다
    violation: 없음
    source: FR3.1

  - id: BR4.3
    statement: 기한 변경과 기록은 함께 저장되거나 함께 저장되지 않는다
    category: constraint
    applies_to: Loan.due_date, LoanExtension
    trigger: 저장할 때
    logic: IF 둘 가운데 하나라도 저장하지 못한다 THEN 둘 다 되돌리고 실패로 답한다
    violation: 반납 기한이 이전 그대로다
    source: NFR2

  - id: BR4.4
    statement: 검사한 뒤 대여가 바뀌었으면 연장하지 않는다
    category: constraint
    applies_to: Loan.status, Loan.due_date
    trigger: 저장할 때
    logic: >
      IF 아직 대여 중이고 기한이 검사할 때와 같다 THEN 저장한다.
      ELSE 되돌리고, 대여를 다시 읽어 BR2.1부터 다시 검사한 이유로 거절한다.
      저장소도 한 대여의 두 번째 기록을 받지 않는다. 거기서 막히면 BR2.3의 이유로 거절한다.
    violation: BR2.1이나 BR2.3의 문장(409)
    source: NFR1

  - id: BR4.5
    statement: 거절하면 아무것도 바꾸지 않고 가장 먼저 걸린 이유 하나를 한국어로 알린다
    category: policy
    applies_to: 연장 요청
    trigger: 검사에서 걸렸을 때
    logic: BR1.1, BR1.2, BR2.1, BR2.2, BR2.3, BR3.1, BR3.2의 순서로 검사하고 처음 걸린 것에서 멈춘다
    violation: 없음
    source: FR2.6

  - id: BR5.1
    statement: 대여를 조회하면 연장한 적이 있는지 알려 준다
    category: policy
    applies_to: 대여 조회와 처리의 응답
    trigger: 대여를 돌려줄 때
    logic: IF 연장 기록이 있다 THEN 연장함 ELSE 연장하지 않음. 이전 기한과 연장한 사람은 알리지 않는다
    violation: 없음
    source: FR3.2

  - id: BR5.2
    statement: 목록을 읽는 횟수는 대여 수에 따라 늘지 않는다
    category: constraint
    applies_to: 대여 목록
    trigger: 목록을 조회할 때
    logic: 연장 기록을 대여와 함께 한 번에 읽는다
    violation: 대여 1건과 20건의 질의 횟수가 다르면 잘못이다
    source: NFR5

  - id: BR5.3
    statement: 이 기능이 없던 때에 저장한 대여도 그대로 조회하고 연장할 수 있다
    category: constraint
    applies_to: 이미 있는 데이터
    trigger: 새 버전을 시작할 때
    logic: 기록을 담을 곳이 없으면 만들고 이미 있는 데이터는 바꾸지 않는다. 기록이 없는 대여는 연장하지 않은 것이다
    violation: 없음
    source: NFR3

  - id: BR6.1
    statement: 연장할 수 있는 대여에만 연장 입력을 보인다
    category: policy
    applies_to: 대여 내역의 "처리" 칸
    trigger: 대여 내역을 보일 때
    logic: IF 대여 중이고 연체가 아니고 연장한 적이 없고 지금 기한이 오늘 + 30일보다 앞이다 THEN 보인다 ELSE 감춘다. 역할과 빌린 사람은 따지지 않는다
    violation: 없음
    source: FR4.1, FR4.2

  - id: BR6.2
    statement: 고를 수 있는 날짜는 지금 기한의 다음 날부터 오늘 + 30일까지다
    category: validation
    applies_to: 새 반납 기한 입력
    trigger: 날짜를 고르거나 연장 버튼을 누를 때
    logic: IF 날짜가 비었거나 처리 중이다 THEN 버튼을 끈다. IF 날짜가 범위 밖이다 THEN 요청을 보내지 않는다
    violation: 브라우저가 입력 옆에서 안내한다. 대여 신청과 같다
    source: FR4.1

  - id: BR6.3
    statement: 연장이 한 번뿐이라고 미리 알린다
    category: policy
    applies_to: 연장 입력
    trigger: 연장 입력이 보일 때
    logic: 입력과 버튼 아래에 "한 번만 연장할 수 있습니다"를 늘 보인다. 연장 입력이 없으면 이 문장도 없다. 화면 읽기 프로그램에는 날짜 입력의 설명으로 들린다
    violation: 없음
    source: FR2.5

  - id: BR6.4
    statement: 연장에 성공하면 새로고침하지 않아도 행이 바뀐다
    category: policy
    applies_to: 대여 내역
    trigger: 연장에 성공했을 때
    logic: 목록을 다시 읽는다. 그 행에 새 기한과 "(연장함)"이 보이고 연장 입력이 사라진다
    violation: 없음
    source: FR4.3

  - id: BR6.5
    statement: 연장한 대여에는 상태와 상관없이 "(연장함)"을 보인다
    category: policy
    applies_to: 대여 내역의 "반납 기한" 칸
    trigger: 대여 내역을 보일 때
    logic: IF 연장한 적이 있다 THEN 날짜 바로 뒤에 "(연장함)"을 붙인다. 연체되거나 반납해도 남는다
    violation: 없음
    source: FR3.2, FR4.3

  - id: BR6.6
    statement: 연장이 거절되면 이유를 보이고 고른 날짜를 남긴다
    category: policy
    applies_to: 화면 위쪽의 오류 자리, 연장 입력
    trigger: 서버가 거절했거나 서버에 연결하지 못했을 때
    logic: 서버가 보낸 문장을 그대로 보인다. 목록을 다시 읽지 않는다. 행, 연장 입력, 고른 날짜가 그대로다
    violation: 없음
    source: FR4.4

  - id: BR6.7
    statement: 연장 입력과 버튼은 이름이 있고 키보드만으로 쓸 수 있다
    category: constraint
    applies_to: 연장 입력
    trigger: 연장 입력이 보일 때
    logic: 날짜 입력의 이름은 "새 반납 기한", 버튼의 이름은 "연장"이다. 입력에서 엔터를 눌러도 연장된다
    violation: 없음
    source: NFR6
```

## 요약

| 묶음 | 규칙 | 요구사항 |
|---|---|---|
| BR1 권한 | 로그인해야 한다. 직원은 자기 것, 관리자는 전부 | FR1.1, FR1.2, FR1.4, NFR4 |
| BR2 대여의 조건 | 대여 중이고, 연체가 아니고, 연장한 적이 없다 | FR2.1, FR2.2, FR2.5 |
| BR3 날짜의 조건 | 지금 기한보다 늦고 오늘부터 30일 이내다. 서울 날짜로 센다 | FR2.3, FR2.4 |
| BR4 적용 | 기한만 바꾸고 기록을 함께 저장한다. 그 사이 바뀌었으면 거절한다 | FR1.3, FR2.6, FR3.1, NFR1, NFR2 |
| BR5 조회 | 연장 여부를 알려 준다. 전에 만든 데이터도 된다 | FR3.2, NFR3, NFR5 |
| BR6 화면 | 보이는 조건, 날짜 범위, 안내, 성공과 거절의 표시 | FR2.5, FR3.2, FR4.1~FR4.4, NFR6 |
