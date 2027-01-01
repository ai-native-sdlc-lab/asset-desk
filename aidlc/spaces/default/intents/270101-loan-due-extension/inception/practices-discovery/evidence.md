# Evidence

팀이 일하는 방식을 저장소에서 찾고 인터뷰로 정한 기록이다. 확인한 사실, `org.md`의 기본값, 추론, 인터뷰 결정을 나누어 적는다.

**근거가 적다.** 전체 기록은 커밋 6개와 PR 2개이고, 약 15시간(2026-12-31 22:38 ~ 2027-01-01 13:44) 안에 모두 만들어졌다. 첫 커밋 `7de82b4`에 코드와 테스트가 한꺼번에 들어왔고, 그 뒤의 두 PR은 문서와 설정만 바꿨다. 기능을 추가한 PR은 아직 없다.

## 살펴본 것

| 대상 | 알게 된 것 |
|---|---|
| git 기록과 브랜치(로컬 사본만, fetch 안 함) | 브랜치 이름, 병합 방식, 커밋 문장, 커밋한 계정 |
| `README.md` | 병합 절차, 검사 명령, 알려진 한계 |
| `.github/workflows/gate-test.yml`, `gate-judge.yml` | CI가 도는 시점과 권한 |
| `.sdlc/policy.toml`, `requirements.toml`, `trace.toml`, `work/` | 합격 기준, 요구사항과 테스트의 연결, 작업 항목 |
| `backend/pyproject.toml`, `frontend/package.json`, `tsconfig.json`, `vite.config.ts` | 검사 도구와 설정 |
| `backend/app/services.py`, `main.py`, `backend/tests/conftest.py`, `test_loans.py`, `frontend/src/Dashboard.tsx`, `LoanTable.tsx`, `api.ts`, `App.test.tsx` | 코드와 테스트의 관례 |
| `aidlc/spaces/default/memory/org.md`, `team.md`, `project.md` | 기본값과 이미 정해진 규칙. `team.md`와 `project.md`의 다섯 영역은 비어 있다 |

코드 지식 문서(`aidlc/spaces/default/codekb/asset-desk/`)에서 참고한 것:

| 문서 | 쓴 곳 |
|---|---|
| `code-structure.md` | 계층 구분, 오류 처리, 테스트 작성 관례 |
| `technology-stack.md` | 도구와 버전, 배포 설정과 마이그레이션 도구가 없다는 점 |
| `dependencies.md` | 서버와 화면에 따로 적힌 한도와 타입, 외부 워크플로 참조, 요구사항 연결 |
| `code-quality-assessment.md` | 시험하지 않는 경우, 커버리지 기준의 위치, ESLint와 Prettier가 없다는 점 |
| `architecture.md` | 화면, 서버, DB가 이미 이어진 구조, `create_all`의 한계 |
| `business-overview.md` | 업무 규칙과 `REQ-*`의 대응 |

테스트, 린트, 빌드는 실행하지 않았다. 통과 여부와 커버리지 수치는 모른다.

## 확인한 사실

### Way of Working

- 첫 커밋을 뺀 모든 변경이 PR로 `main`에 들어왔다: PR #1(`d9ca459`, 브랜치 `docs/gate`), PR #2(`6a90a51`, 브랜치 `chore/aidlc-records`).
- 두 PR 모두 부모가 둘인 병합 커밋이며 브랜치의 커밋이 그대로 남아 있다(`7141f03`, `dbdc022`, `701dbb9`).
- 두 브랜치 모두 당시의 `main`에서 나왔다. 마지막 커밋부터 병합까지 약 15분(#1)과 약 5시간 41분(#2)이 걸렸다.
- 병합에는 `quality-gate` 통과와 역할별 승인이 필요하고, 한 사람이 모든 역할을 맡는다(`README.md:50`).
- 병합 커밋 2개는 사람 계정이 만들었다. 나머지 4개는 사람 계정 2개(`7de82b4`, `7141f03`), 봇 계정 2개(`dbdc022`, `701dbb9`)다.
- PR마다 작업 항목이 하나씩 들어 있다: #1에 `WORK-0001`, #2에 `WORK-0002`. 둘 다 `kind = "chore"`, `mode = "standard"`이고 봇 계정이 커밋했다.
- 원문의 뜻이 바뀌면 `revision`을 올린다는 규칙이 있다(`.sdlc/requirements.toml:1`). `trace.toml`은 요구사항 8개를 모두 테스트에 잇는다.
- GitHub가 만든 병합 커밋을 빼면 커밋 제목은 모두 한국어다. 첫 커밋 뒤로는 "README에 병합 절차를 적는다"처럼 현재형 한 문장이다.
- `aidlc/`의 기록은 저장소에 넣고 `.claude/`는 넣지 않는다(`701dbb9`, `.gitignore:11-12`, `.sdlc/policy.toml:21-23`).

### Walking Skeleton

- 저장소에는 이 관행에 대한 기록이 없다.
- 화면 → API → DB의 경로는 신청, 승인, 반납까지 이미 구현되어 있다(`architecture.md`).
- 이번 작업의 `classic` 범위는 이 단계를 끈다(`.claude/scopes/aidlc-classic.md:6`, `skeleton: off`). 프레임워크의 설정이지 팀의 선택이 아니다.

### Testing Posture

- 실패하는 테스트를 먼저, 같은 변경에서 쓴다는 규칙이 `team.md:68`에 있다. 설치한 test-pro 플러그인이 넣은 규칙이며 `Methodology` 항목은 비어 있다.
- 서버 테스트는 HTTP 요청과 임시 SQLite 파일을 쓰고 시계만 바꾼다(`backend/tests/conftest.py:23-49`). 경계값과 동시 승인도 확인한다(`test_loans.py:33-46, 110-120`).
- 화면 테스트는 `fetch`를 대신한다(`frontend/src/App.test.tsx:23-33`). 화면과 서버를 함께 시험하는 도구나 테스트는 없다.
- 게이트의 커버리지 기준은 `changed_lines = 80`, `changed_branches = 70`, `max_drop = 1.0`이다(`.sdlc/policy.toml:27-30`). 도구 설정에는 기준이 없다.
- README의 검사 명령(`README.md:37-40`)과 게이트의 검사(`.sdlc/policy.toml:44-77`)는 같은 도구를 쓴다. 게이트는 커버리지와 Semgrep을 더 본다.

### Deployment

- CI는 PR에서 테스트와 판정만 한다(`gate-test.yml:3-4`, `gate-judge.yml:3-6`). 배포 작업, Dockerfile, IaC, 환경 설정, 릴리스 태그가 없다.
- 서버 실행 방법은 로컬 명령뿐이다(`README.md:16-33`). README는 이 저장소를 하네스를 시험하는 샘플이라고 적는다(`README.md:50`).
- 마이그레이션 도구가 없고(`README.md:45`) 시작할 때 `create_all`만 부른다(`backend/app/main.py:148`).
- 이 작업 폴더의 `backend/`에는 DB 파일이 없다. `*.db`는 git에서 빠지므로(`.gitignore:8`) 다른 곳에 있는지는 알 수 없다.

### Code Style

- Ruff는 `E, F, I, B, UP`, 줄 길이 100이다(`backend/pyproject.toml:28-35`). mypy strict는 `app`만 본다(`:37-39`).
- `tsc`는 `strict`에 `noUncheckedIndexedAccess`, `noUnusedLocals`, `noUnusedParameters`를 더했고 테스트 파일도 본다(`frontend/tsconfig.json:8-11, 15`).
- `ruff format`, Prettier, ESLint는 설정, README, 게이트 어디에도 없다.
- 식별자는 영어, 사용자에게 보이는 문장과 주석은 한국어다. 서버 테스트 이름은 영어, 화면 테스트 이름은 한국어 문장이다.
- 업무 규칙은 `services.py`에 모여 있고(`services.py:1`) 라우트는 부르기만 한다(`main.py:102-114`). 화면의 서버 호출은 `api.ts`를 거친다.

## `org.md`의 기본값과 다른 점

| `org.md`의 기본값 | 근거나 이미 있는 규칙 |
|---|---|
| 작업 브랜치를 squash로 `main`에 합친다 | PR 2개 모두 병합 커밋이다 |
| 구현용 작업 브랜치의 병합 대상이 `main`이다 | `main`에는 게이트와 승인을 거친 PR로만 들어간다(`README.md:50`). 병합은 사람이 한다(`team.md:57`) |
| 정한 방식이 없으면 구현 뒤에 테스트를 쓴다(`test-after`) | 실패하는 테스트를 먼저 쓴다(`team.md:68`) |
| `classic`에는 새 테스트의 하한을 더하지 않는다 | 게이트가 변경한 줄 80%, 변경한 분기 70%를 요구한다 |
| 병합하면 staging에 배포하고 운영은 따로 승인받는다 | 배포 환경도 배포 설정도 없다 |
| Prettier, Black, ESLint 등을 CI에서 돌린다 | Ruff, mypy, `tsc`만 쓴다 |

`team-practices.md`는 모든 줄에서 오른쪽을 따른다. `Methodology`를 비워 두면 코드 생성 단계가 `test-after`를 쓰게 되므로 `tdd`로 채웠다.

## 인터뷰 결정

`practices-discovery-questions.md`의 답이다. 사람은 2027-01-01T06:01:30Z에 "제안대로 해줘"라고 답했다.

| 질문 | 결정 | 정한 쪽 |
|---|---|---|
| Q1 PR을 합치는 방식 | 병합 커밋으로 합치고 브랜치의 커밋을 남긴다 | 사람(제안을 받아들임) |
| Q2 기능을 올리는 단위 | `feature/loan-extension`에 모아 PR 하나로 올린다 | 사람(제안을 받아들임) |
| Q3 얇은 전체 흐름 먼저 만들기 | 만들지 않는다 | 사람(제안을 받아들임) |
| Q4 코드 모양을 맞추는 도구 | 지금 도구를 그대로 쓴다 | 사람(제안을 받아들임) |
| Q5 테스트를 먼저 쓰는 범위 | 서버와 화면 모두 | 사람(제안을 받아들임) |
| Q6 병합 게이트용 기록 | AI가 같은 PR에서 모두 쓰고 사람이 확인한다 | 사람(제안을 받아들임) |
| Q7 앱이 돌아가는 곳 | 없다. `main`에 병합하면 끝난다 | 사람(제안을 받아들임) |
| Q8 지켜야 하는 데이터 | 있다고 보고 만든다 | **AI**. 제안이 없던 질문이라 안전한 쪽을 골랐다. 사람이 말한 사실이 아니다 |

## 추론

사실과 답에서 짐작한 것이며 팀이 직접 말한 적은 없다.

- Q2, Q3, Q6은 이번 기능에 대해 물었다. `team-practices.md`에는 앞으로도 쓸 팀의 관행으로 넓혀 적었다.
- `Integration branch`를 `main`으로 적었다. 두 PR이 모두 `main`으로 들어갔고, AI-DLC 기록을 저장소에 넣는 준비도 `main`에 병합되었다. 기록 자체는 아직 커밋되지 않았다.
- 구현용 작업 브랜치를 기능 브랜치에 합친다고 적은 것은 Q2의 답에서 따라 나온다.
- 업무 규칙이 바뀌면 README도 같은 PR에서 바꾼다고 적은 것은 `requirements.toml`이 README의 문장을 원문으로 가리키기 때문이다(`dependencies.md`). 실제로 그렇게 한 PR은 아직 없다.
- 봇 계정이 만든 `701dbb9`는 `.sdlc/policy.toml`을 바꿨고 사람이 병합했다. "합격 기준은 고치지 않는다"(`team.md:59`)는 규칙과 다르지만, 이 저장소에 그 규칙이 생기기 전의 일이거나 사람이 시킨 일일 수 있다. 앞으로의 관행으로 보지 않았다.

## 남은 불확실성

묻지 않은 것:

- 화면과 서버를 함께 띄우는 자동 테스트를 더할지. 저장소에 그런 테스트가 없다는 사실만 적었다.
- 구현용 작업 브랜치를 기능 브랜치에 합칠 때 병합 커밋을 쓸지 squash할지. Q1은 `main`에 합치는 PR만 물었다.

확인하지 못한 것:

- 지켜야 할 데이터가 든 DB가 실제로 있는지.
- 게이트의 판정 코드는 외부 저장소에 있고 `main`을 따라간다(`gate-test.yml:10`, `gate-judge.yml:12`). 그래서 기준이 이 저장소와 관계없이 바뀔 수 있다.
- 민감 경로(`services.py`, `main.py`, `security.py`)를 바꿀 때 어떤 승인이 더 필요한지. 기한 연장은 앞의 두 파일을 바꿀 가능성이 높다.
- 기능 추가 작업 항목에 쓸 `kind`와 `mode` 값, 그리고 작업 항목이 꼭 있어야 하는지. 지금까지는 `chore`와 `standard`만 쓰였다.
- GitHub의 브랜치 보호 설정, 허용하는 병합 방식, PR의 작성자와 승인 기록은 로컬 git에 없다.
- 병합한 브랜치를 지우는지는 알 수 없다. 로컬 사본에는 `origin/chore/aidlc-records`가 남아 있고 `docs/gate`는 없다.
