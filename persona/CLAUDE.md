# CLAUDE.md — persona/

## 역할
캐릭터의 정체성을 정의하는 단일 진실 공급원(Single Source of Truth).
이 폴더의 내용이 모든 System Prompt와 학습 데이터의 기준이 됨.

---

## 파일 구조
| 파일 | 설명 |
|------|------|
| `character_bible.yaml` | 캐릭터 전체 정의 (성격, 말투, 세계관, 금기 등) |
| `system_prompt.txt` | 추론 서버에서 사용하는 System Prompt |

---

## 수정 규칙

- `character_bible.yaml` 수정 시 **반드시 사용자 승인 후 진행.**
- 캐릭터 정의 변경은 학습 데이터 및 System Prompt에 영향을 미치므로
  변경 범위와 영향을 Plan으로 먼저 보고할 것.
- 금기 항목(forbidden)은 절대 임의로 삭제하거나 수정하지 말 것.
