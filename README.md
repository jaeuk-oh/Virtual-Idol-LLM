# Virtual Idol LLM — Persona Brain System

버추얼 아이돌용 LLM 기반 Persona Alignment 시스템.
가상 캐릭터의 정체성·톤·세계관을 장기 대화에서도 일관되게 유지하는 LLM Brain 엔진.

---

## 핵심 목표

- **Persona Consistency**: 10턴 이상 대화에서 캐릭터 정체성 유지
- **Persona Drift 최소화**: LoRA 파인튜닝으로 캐릭터를 모델에 내재화
- **단순 챗봇이 아님**: Adapter 기반 Persona Alignment 구조

---

## 기술 스택

| 영역 | 기술 |
|------|------|
| Base Model | Qwen 2.5 7B (MLX 4bit quantized) |
| Fine-Tuning | MLX-LM LoRA (Mac M1 로컬) |
| API 서버 | FastAPI + SSE Streaming |
| DB / 세션 | Supabase |
| Frontend | Streamlit (MVP) |
| 환경 관리 | uv / Python 3.13 |

---

## 시스템 구조

```
[Character Bible]
      ↓
[합성 데이터 생성 (Claude)]
      ↓
[MLX-LM LoRA 학습] → [LoRA Adapter]
      ↓
[FastAPI 추론 서버]
├── Persona Alignment (System Prompt + Memory)
├── Context Window 관리 (자동 요약)
└── Supabase 세션 저장
      ↓
[Streamlit Web UI]
```

---

## 성능 기준 (Acceptance Criteria)

| 항목 | 목표 |
|------|------|
| 첫 토큰 응답 시간 | 2초 이내 |
| 동시 사용자 | 10명 이상 처리 |
| Persona 일관성 | 10턴 이상 유지 |
| 세션 유지 | 사용자별 독립 세션 |

---

## 개발 현황

| Phase | 내용 | 상태 |
|-------|------|------|
| Phase 1 | 환경 세팅 (MLX-LM, Qwen 2.5 7B 다운로드, 추론 테스트) | ✅ 완료 |
| Phase 2 | 페르소나 설계 (Character Bible) | ✅ 완료 |
| Phase 3 | 학습 데이터 생성 | ✅ 완료 |
| Phase 4 | LoRA 파인튜닝 | ✅ 완료 |
| Phase 5 | Persona Alignment 구조 | ✅ 완료 |
| Phase 6 | FastAPI 추론 서버 | ✅ 완료 |
| Phase 7 | Streamlit Web UI | ✅ 완료 |
| Phase 8 | 평가 및 시각화 | 🔲 대기 |

---

## 알려진 문제 & 해결

### [Phase 1] 베이스 모델 응답 중 언어 혼용 발생

**발견일**: 2026-02-22
**증상**: 한국어 입력에 대한 응답이 중간에 중국어로 전환됨

```
...기술 등广泛来说，我可以帮助解答问题...
```

**원인**: 베이스 모델(Qwen)이 다국어 혼합 학습 데이터로 학습되어 있으며,
페르소나 및 언어 지시가 없는 상태에서 언어 혼용이 발생함.

**해결 방법**: LoRA 파인튜닝 시 한국어 페르소나 데이터로 학습하면 해결됨.
System Prompt에 언어 지시 추가로도 완화 가능.

**상태**: ✅ Phase 4 LoRA 파인튜닝 완료 + System Prompt에 중국어 금지 지시 추가로 해결

---

### [Phase 3] YouTube 자막 수집 중 IP 차단 발생

**발견일**: 2026-02-23
**증상**: `youtube-transcript-api` 로 대량 수집 시 25개 이후 IP 차단됨

**원인**: YouTube가 스크립트 반복 요청을 봇으로 인식하여 차단

**현재 상태**: 24개 수집 완료, 229개 미수집 (찬의방 253화 중)

**해결 방법 (추후 적용)**:
브라우저 로그인 쿠키를 활용하면 실제 사용자 요청으로 인식되어 차단 우회 가능
```bash
# Safari 쿠키 사용 (YouTube에 로그인된 상태여야 함)
yt-dlp --cookies-from-browser safari \
  --write-auto-sub --sub-lang "ko,en" --skip-download \
  -o "data/raw/youtube/%(id)s.%(ext)s" \
  "PLAYLIST_URL"
```

**상태**: 🔲 추후 쿠키 방식으로 재수집 예정. 현재는 수집된 24개로 진행

---

## Phase 1 추론 벤치마크 (베이스 모델 기준)

| 항목 | 측정값 |
|------|--------|
| 첫 토큰까지 시간 | ~1.2초 ✅ |
| 생성 속도 | 14.7 tok/s |
| 피크 메모리 | 4.37 GB / 16GB |
| 100토큰 응답 시간 | 약 7초 |

---

## 핵심 설계 결정

### MLX-LM 선택 이유 (vs PyTorch + Transformers)
- Mac M1 16GB 환경에서 클라우드 GPU 없이 LoRA 학습까지 완결하기 위함
- PyTorch MPS 백엔드 대비 2~3배 빠른 학습 속도
- Apple Silicon 통합 메모리 구조에 최적화된 메모리 효율

### 합성 데이터 생성 전략
- Claude를 통해 직접 대화 데이터 생성 (API 비용 없음)
- Character Bible 기반으로 일관된 페르소나 데이터 생성
- 규모 확장 필요 시 OpenAI gpt-4o-mini API 활용

### 스크립트 경로 설계 (`Path(__file__).parent.parent`)
- 모든 데이터 수집 스크립트는 절대경로 하드코딩 대신 `__file__` 기준 상대경로 사용
- 누가 어느 환경에서 실행해도 경로가 깨지지 않도록 이식성(portability) 확보
- `data/scripts/script.py` 기준: `.parent` → `data/scripts/`, `.parent.parent` → `data/`

---

## 로컬 실행 방법

```bash
# 의존성 설치
uv sync

# 터미널 1: FastAPI 추론 서버
uv run uvicorn server.main:app --host 0.0.0.0 --port 8000

# 터미널 2: Streamlit UI
uv run streamlit run ui/app.py

# CLI 테스트 (서버 없이 직접 실행)
uv run python server/chat_local.py
```

---

## 폴더 구조

```
Virtual-Idol-LLM/
├── persona/       # 캐릭터 정의 (Character Bible)
├── data/          # 학습 데이터 생성 및 처리
├── training/      # MLX-LM LoRA 학습 파이프라인
├── server/        # FastAPI 추론 서버
├── ui/            # Streamlit MVP UI
├── eval/          # 평가 및 시각화 스크립트
├── models/        # 모델 파일 (gitignore)
└── logs/          # 학습 및 평가 로그 (gitignore)
```
