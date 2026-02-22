# CLAUDE.md — data/

## 역할
LoRA 학습에 사용할 합성 대화 데이터의 생성, 변환, 관리.

---

## 폴더 구조
| 경로 | 설명 |
|------|------|
| `raw/` | Claude가 생성한 원본 데이터 (수정 금지) |
| `processed/` | JSONL 변환 완료 데이터 (train.jsonl / valid.jsonl) |
| `scripts/convert.py` | raw → JSONL 변환 스크립트 |

---

## 데이터 규칙

- `raw/` 파일은 원본 보존 목적이므로 **직접 수정 금지.**
- 데이터 포맷은 MLX-LM ChatML 형식을 따름:
  ```json
  {"messages": [
    {"role": "system", "content": "..."},
    {"role": "user", "content": "..."},
    {"role": "assistant", "content": "..."}
  ]}
  ```
- train / valid 비율: **90 / 10**
- 데이터 추가 또는 재생성 시 사용자에게 보고 후 진행.
