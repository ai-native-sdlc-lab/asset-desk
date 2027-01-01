# Team-Level Rules

> This team's affirmed practices and corrections. Loaded after `org.md` as
> strict-additive guidance.
> Populated by the practices-discovery affirmation gate. Edit at the gate,
> not directly.

## Way of Working

- **Integration branch**: main
- **Changes reach main**: by pull request
- 변경마다 `main`에서 브랜치를 새로 만든다. 이름은 `<종류>/<짧은-영문-이름>`이다(예: `docs/gate`, `chore/aidlc-records`).
- 기능 하나는 기능 브랜치 하나에 모아 PR 하나로 올린다. 구현을 여러 작업 브랜치나 worktree로 나누면 기능 브랜치에서 시작해 그 기능 브랜치에 합친다. `main`에는 바로 합치지 않는다.
- PR은 `quality-gate`를 통과하고 역할별 승인을 받아야 병합된다. 한 사람이 모든 역할을 맡는다.
- PR은 병합 커밋으로 합치고 브랜치의 커밋을 그대로 남긴다. squash하지 않는다.
- PR마다 작업 항목 `.sdlc/work/WORK-NNNN.toml`을 하나 넣는다. 업무 규칙이 바뀌면 README, `.sdlc/requirements.toml`, `.sdlc/trace.toml`도 같은 PR에서 맞춘다. 이 기록은 AI가 쓰고 사람이 확인한다.
- 커밋 제목은 무엇이 달라지는지 한국어 한 문장으로 쓴다. 이유가 필요하면 본문에 적는다.

## Walking Skeleton

- 전체를 관통하는 얇은 버전을 먼저 만드는 단계는 두지 않는다. 화면, API, DB가 이미 이어져 있어 새 기능을 그 위에 바로 더한다.

## Testing Posture

- **Methodology**: tdd
- **Methodology evidence**: `team.md`의 "Test-first habits" 규칙이 이미 테스트를 먼저 쓰도록 정하고 있고, 이를 서버와 화면에 모두 적용하기로 사람이 정했다(2027-01-01).
- **Ordering**: 서버와 화면 모두, 요구사항마다 실패하는 테스트를 먼저 쓰고 그 테스트를 통과시키는 코드를 같은 변경에 넣는다.
- 서버는 HTTP 요청과 실제 SQLite 파일로 시험하고, 가짜로 바꾸는 것은 시계뿐이다. 권한, 경계값, 동시 처리는 서버 테스트에서 확인한다.
- 화면은 `fetch`의 응답을 정해 놓고 사용자가 하는 동작으로 시험한다. 화면과 서버를 함께 띄우는 자동 테스트는 지금 없다.
- PR을 올리기 전에 `backend`에서 `uv run ruff check . && uv run mypy && uv run pytest`를, `frontend`에서 `npm run typecheck && npm test`를 통과시킨다.
- 커버리지 하한은 게이트의 기준을 따른다: 변경한 줄 80%, 변경한 분기 70%, 전체 하락 1.0 이내.

## Guard Policy

<!-- Affirmed by the team. Mode: strict, relaxed, or off. Strict here holds for every intent, whatever one person asks in chat; relaxed or off here applies to every intent whose policy came from its scope, unless project.md or the person sets another; changing this line changes it. A section under the retired Change Control heading, written by an earlier release, is still read. -->

## Deployment

- 배포하는 환경이 없다. CI는 병합 전 검사만 하고, `main`에 병합하면 작업이 끝난다.
- 저장 구조를 바꿀 때는 이미 데이터가 든 DB가 있다고 보고 만든다. 그런 DB가 실제로 확인된 것은 아니며 안전한 쪽을 고른 것이다. 마이그레이션 도구가 없어 앱이 기존 테이블을 바꾸지 못하므로, 기존 테이블과 데이터를 그대로 두어도 동작하는 방법을 쓴다.

## Code Style

- Python은 Ruff(`E, F, I, B, UP`, 줄 길이 100)와 mypy strict(`app`)를, TypeScript는 `tsc` strict를 통과해야 한다.
- 형식을 맞추는 도구(`ruff format`, Prettier)와 ESLint는 쓰지 않고 주변 코드의 모양을 따른다.
- 식별자는 영어로, 사용자에게 보이는 문장과 주석은 한국어로 쓴다. 주석은 짧게, 주로 이유를 적는다.
- 테스트 이름은 서버에서는 영어로, 화면에서는 한국어 문장으로 쓴다.
- 업무 규칙과 권한 검사는 `backend/app/services.py`에 모으고 라우트는 부르기만 한다. 규칙 위반은 `DomainError`의 하위 클래스로 내고, 현재 시각은 인자로 받는다.
- 화면의 서버 호출은 `frontend/src/api.ts`에, 목록 상태는 `Dashboard`에 모은다. 화면은 버튼만 감추고 권한은 서버가 검사한다.
## Forbidden

<!-- Team-specific forbidden patterns -->

## Mandated

<!-- Team-specific mandates -->

## Corrections

<!-- Self-learning loop appends here. -->

## Rules from the sdlc-verify plugin
<!-- plugin:sdlc-verify:rules:0:ec7e36f7 -->
<!-- The sdlc-verify plugin owns this section and plugin sync rewrites it; put the team's own rules in team.md, outside this section. -->
### 품질 게이트

- 병합, 배포, 승인은 사람이 한다. 커밋과 푸시는 사람이 요청할 때만 한다.
- 테스트를 지우거나 약하게 만들거나 검사를 꺼서 통과시키지 않는다.
- 합격 기준(`.sdlc/policy.toml`)과 CI 설정(`.github/`)은 고치지 않는다. 바꿔야 하면 사람에게 이유를 설명한다.
- 커밋하기 직전에 `bun .claude/tools/sdlc-verify-checkpoints.ts <작업 폴더>`를 실행해 단계별 승인을 작업 기록에 옮긴다. 이 값은 손으로 적거나 고치지 않는다.
- 비밀키나 개인정보를 발견하면 값은 쓰지 않고 위치만 알린다.
<!-- /plugin:sdlc-verify:rules:0:ec7e36f7 -->

## Rules from the test-pro plugin
<!-- plugin:test-pro:rules:0:288bead8 -->
<!-- The test-pro plugin owns this section and plugin sync rewrites it; put the team's own rules in team.md, outside this section. -->
### Test-first habits

- Write the failing test before the code that makes it pass, in the same change.
- Name each test after the behaviour it proves, not the function it calls.
- Every fixed bug gets a regression test that fails without the fix.
<!-- /plugin:test-pro:rules:0:288bead8 -->
