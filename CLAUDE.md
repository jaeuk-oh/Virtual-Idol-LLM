# CLAUDE.md (Global)

## 프로젝트 개요
버추얼 아이돌용 LLM 기반 Persona Alignment 시스템.
가상 캐릭터의 정체성·톤·세계관을 일관되게 유지하는 LLM Brain 엔진 구축.

---

## 브랜치 네이밍 규칙

| prefix | 사용 상황 | 예시 |
|--------|----------|------|
| `feature/` | 신규 기능 추가 / 기존 기능 업데이트 | `feature/lora-training-pipeline` |
| `fix/` | 버그 및 오류 수정 | `fix/session-memory-leak` |
| `refactor/` | 기능 변경 없이 코드 구조 개선 | `refactor/inference-server` |
| `docs/` | 문서 작성 및 수정 | `docs/update-readme` |
| `chore/` | 설정 파일, 의존성 등 기타 작업 | `chore/update-dependencies` |
| `eval/` | 평가 스크립트 추가 및 수정 | `eval/persona-consistency-test` |

⚠ **브랜치 생성 전 반드시 사용자에게 허가를 받을 것.**

---

## 커밋 규칙

⚠ **커밋 실행 전 반드시 사용자에게 커밋 메세지를 보고하고 허가를 받을 것.**

### 커밋 메세지 포맷
```
<type>: <subject>

<body> (선택)
```

### type 목록
| type | 설명 |
|------|------|
| `feat` | 새 기능 추가 |
| `fix` | 버그 수정 |
| `refactor` | 코드 리팩토링 |
| `docs` | 문서 수정 |
| `chore` | 설정 / 의존성 변경 |
| `test` | 테스트 코드 추가 / 수정 |
| `eval` | 평가 스크립트 추가 / 수정 |

### 예시
```
feat: FastAPI SSE streaming 응답 구현

세션별 스트리밍 응답을 지원하는 /chat 엔드포인트 추가.
```

---

## 보안 규칙

- `.env`, `.env.*` 등 비밀키가 포함된 파일은 **절대 열지 말 것.**
- 위 파일에 접근이 필요한 경우 사용자에게 질문할 것.
- 비밀키, API 키, 토큰 등을 코드에 하드코딩 금지.
- 환경변수는 반드시 `.env.example`에 키 이름만 명시.

---

## 코드 작성 규칙

⚠ **코드 작성 전 반드시 Plan을 먼저 작성하여 사용자에게 보고하고 승인을 받은 후 진행.**

- Plan에는 다음을 포함:
  - 변경할 파일 목록
  - 각 파일에서 할 작업 요약
  - 예상되는 영향 범위

---

## README 업데이트 규칙

⚠ **다음 상황이 발생할 때마다 반드시 README.md를 업데이트할 것.**

- 새로운 문제(이슈) 발견 시 → `## 알려진 문제 & 해결` 섹션에 추가
- 문제 해결 시 → 해당 항목에 해결 방법 기록
- Phase 완료 시 → `## 개발 현황` 섹션 업데이트
- 핵심 설계 결정이 변경될 때 → `## 핵심 설계 결정` 섹션 업데이트

---

## 기술 스택 요약

| 영역 | 기술 |
|------|------|
| Base Model | Qwen 2.5 7B |
| Fine-Tuning | MLX-LM LoRA (Mac M1) |
| API 서버 | FastAPI + SSE |
| DB / 세션 | Supabase |
| Frontend | Streamlit |
| 환경 관리 | uv |
| Python | 3.13 |

---

## 폴더별 CLAUDE.md 위치

각 주요 폴더에는 해당 영역 전용 CLAUDE.md가 존재함.

- `persona/CLAUDE.md` — 캐릭터 설계 규칙
- `data/CLAUDE.md` — 데이터 생성 및 처리 규칙
- `training/CLAUDE.md` — 학습 파이프라인 규칙
- `server/CLAUDE.md` — 추론 서버 규칙
- `ui/CLAUDE.md` — UI 규칙
- `eval/CLAUDE.md` — 평가 스크립트 규칙
