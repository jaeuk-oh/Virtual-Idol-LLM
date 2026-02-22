# CLAUDE.md — training/

## 역할
MLX-LM 기반 LoRA 파인튜닝 파이프라인 관리.

---

## 파일 구조
| 파일 | 설명 |
|------|------|
| `config.yaml` | LoRA 학습 하이퍼파라미터 설정 |
| `train.py` | 학습 실행 스크립트 |
| `checkpoints/` | 체크포인트 저장 디렉토리 (gitignore) |

---

## 학습 규칙

- 학습 실행 전 반드시 `config.yaml` 설정값을 사용자에게 보고할 것.
- M1 16GB 메모리 제약으로 `batch_size=1` 유지.
- 체크포인트는 `checkpoints/` 에만 저장하며 git에 포함하지 않음.
- 학습 로그는 `logs/` 에 저장.
- config.yaml 하이퍼파라미터 변경 시 반드시 사용자 승인 후 진행.

---

## 기본 하이퍼파라미터 기준값
| 파라미터 | 기준값 |
|----------|--------|
| batch_size | 1 |
| lora_rank | 8 |
| lora_layers | 8 |
| learning_rate | 1e-4 |
| max_seq_length | 1024 |
