## Review

**Verdict:** READY
**Reviewer:** aidlc-product-lead-agent
**Date:** 2027-01-01T06:17:58Z
**Iteration:** 1
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Major | aidlc/spaces/default/intents/270101-loan-due-extension/inception/refined-mockups/mockups.md > 관리자가 보는 대여 내역, 화면의 상태 "서버가 거절" (mockup.html, mockup.png) | 시안은 거절 문장이 "대여 내역" 표 바로 위에 보이는 것처럼 그렸다. 실제 화면(`frontend/src/Dashboard.tsx`)에서는 문장이 머리글 바로 아래에 나오고, 그 뒤에 "비품" 구역(관리자는 등록 입력 포함)과 "대여 신청" 구역이 있은 다음에야 표가 나온다. 시안은 두 구역을 빼고 그렸다. 그래서 표가 짧아도 연장 버튼을 누른 사람에게는 아무 일도 일어나지 않은 것처럼 보일 수 있다. `accessibility-checklist.md`의 "표가 길면 눈에 보이지 않을 수 있다"는 이 문제를 작게 말한다. | 시안에 두 구역을 넣어 거절 문장과 누른 행의 실제 거리를 보여 준다. 그 위에서 지금 자리를 그대로 둘지, 연장의 거절 문장을 누른 행 가까이에 보일지 정한다. 그대로 둔다면 "보이지 않을 수 있다"는 한계를 `mockups.md`에도 적는다. | New |
| R-02 | Major | aidlc/spaces/default/intents/270101-loan-due-extension/inception/refined-mockups/interaction-spec.md > 사용자 흐름 (확인을 묻는 창), 연장 입력 | 연장은 한 번뿐이고 되돌릴 수 없는데, 누르기 전에 이를 알려 주는 글자가 어느 시안에도 없고 확인도 묻지 않는다. 직원이 하루만 늘려 보거나 날짜를 잘못 고르면 남은 연장 기회가 없어진다. 이 위험은 `interaction-spec.md`에만 적혀 있고 검토 대상인 `mockups.md`와 질문 파일에는 선택지로 나오지 않았다. | 승인하는 사람이 정한다. 입력 옆에 "연장은 한 번만 할 수 있습니다" 같은 안내를 두거나, 확인을 한 번 묻거나, 지금처럼 둔다. 안내나 확인을 두면 `mockups.md`의 표와 화면 조건(UX)에도 적는다. | New |
| R-03 | Minor | aidlc/spaces/default/intents/270101-loan-due-extension/inception/refined-mockups/interaction-spec.md > 거절된 뒤 목록을 새로 읽지 않는 것; mockups.md > UX6 | 서버에는 연장이 저장됐는데 응답이나 목록 읽기가 실패하면, 행에는 옛 기한과 연장 입력이 남는다. 다시 누르면 "이미 연장한 대여입니다"가 나오지만 목록을 새로 읽지 않아 새 기한을 볼 수 없고, 다시 로그인해야 할 수 있다. "새로 읽으면 고른 날짜를 남길 수 없다"는 이유는 그 행에서 입력이 사라지는 경우에만 맞다. 계속 연장할 수 있는 행은 새로 읽어도 입력이 남고, 사라지는 행의 날짜는 더 쓸 데가 없다. | 거절이나 연결 실패 뒤에 목록을 새로 읽을지 다시 판단한다. 지금대로 둔다면 이유를 바로잡고, "저장은 됐는데 응답을 못 받은 경우"를 잘못되는 경우 표에 넣는다. | New |
| R-04 | Minor | aidlc/spaces/default/intents/270101-loan-due-extension/inception/refined-mockups/interaction-spec.md > 거절 문장 | 두 요청이 겹쳐 진 쪽에 어떤 문장을 보일지 표에 없다. 지금 코드의 동시 처리 방식(`backend/app/services.py`의 `_change_status`)을 그대로 따르면 "이미 처리되었거나 처리할 수 없는 상태입니다"가 나와, 표의 문장과 우선순위에 어긋난다. 또 문장의 우선순위는 화면 조건(UX)과 스토리 인수 조건 어디에도 없어 시험 대상에서 빠질 수 있다. | 겹친 요청에서 진 쪽도 표의 문장(이미 연장함, 대여 중이 아님)을 받는지, 기존 일반 문장을 받는지 적는다. 우선순위를 확인하는 조건을 한 줄 더한다. | New |

### Summary

일곱 스토리가 모두 화면에 대응되고 상태, 보이는 조건, 접근성 기준이 구체적이어서 개발을 시작할 수 있다. 승인 전에 볼 것은 거절 이유가 실제로는 표에서 떨어진 곳에 나온다는 점과, 한 번뿐인 연장을 사용자에게 미리 알리지 않는다는 점이다.
