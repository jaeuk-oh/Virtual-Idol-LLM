# CLAUDE.md — server/

## 역할
FastAPI 기반 추론 서버. Persona Alignment, 세션 관리, Streaming 응답 처리.

---

## 파일 구조
| 파일 | 설명 |
|------|------|
| `main.py` | FastAPI 엔트리포인트, 라우터 등록 |
| `inference.py` | MLX 모델 로딩 및 추론 로직 |
| `persona.py` | System Prompt 조합 및 Persona Alignment 로직 |
| `session.py` | Supabase 기반 세션 저장 및 조회 |
| `memory.py` | Context Window 관리 및 자동 요약 전략 |

---

## 개발 규칙

- 환경변수(Supabase URL, API Key 등)는 `.env`에서만 로드. 코드 내 하드코딩 금지.
- `.env` 파일은 절대 열지 말 것. 필요 시 사용자에게 질문.
- Streaming 응답은 SSE(Server-Sent Events) 방식으로 구현.
- 모델은 서버 시작 시 1회만 로딩 (요청마다 재로딩 금지).
- Persona 정보는 Context Window 초과 시에도 반드시 보존.

---

## 성능 기준
| 항목 | 목표 |
|------|------|
| 응답 시작 시간 | 2초 이내 |
| 동시 사용자 | 10명 이상 처리 |
| 세션 유지 | 사용자별 독립 세션 |
