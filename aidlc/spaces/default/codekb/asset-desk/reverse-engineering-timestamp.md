# Reverse Engineering Timestamp

## Run Record

- Date: 2027-01-01
- Commit: 6a90a514927e27ae40a6ffde6b54fb464ee307d1
- Depth: Standard
- 방법: 소스를 읽기만 했다. 테스트, 빌드, 프로그램은 실행하지 않았다.
- 사람이 쓴 파일은 모두 처음부터 끝까지 읽었다. 도구가 만든 잠금 파일 두 개는 버전과 의존 관계만 확인해 아래 `shallow`에 적었다.

## Scope of Analysis

```yaml
scope_version: 1
kind: full
intent: loan-due-extension
fingerprint: f638037adb6e41bd0968431746c5a4aabbd7a79e
analyzed:
  paths:
    - ./
  components:
    - Backend API
    - Backend Services
    - Backend Models
    - Backend Schemas
    - Backend Config
    - Backend Database
    - Backend Security
    - Backend Manage CLI
    - Frontend App
    - Frontend LoginForm
    - Frontend Dashboard
    - Frontend ItemForm
    - Frontend RequestForm
    - Frontend LoanTable
    - Frontend API Client
    - Backend Tests
    - Frontend Tests
    - SDLC Gate Policy
    - CI Workflows
shallow:
  paths:
    - backend/uv.lock
    - frontend/package-lock.json
```
