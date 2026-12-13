# 마운티아 재고 이동을 돕는 AI 팀

동국대 MBA 「프롬프트 기반 AI 활용과 업무 자동화 설계」 과제입니다. 가상 매장 세 곳, 기본 티셔츠 한 종류의 재고로 매장 간 이동을 제안하고 별도로 검토합니다. 실제 회사 데이터, 시스템 연결, 발송은 없습니다.

- [AX 설계 노트](AX-설계-노트.md): 문제, 역할, 판단 기준, 사람의 승인, 검증 계획
- [가상 재고 기준](POLICY.md) · [시연 추천표](추천표.md)
- [전체 실행 프로젝트 다운로드](mountia-ax-source.zip): Codex·Claude Code용 제안/검토 에이전트 설정(숨김 폴더 포함), 가상 CSV, 실행 코드, 테스트, README

## 전체 프로젝트 실행

ZIP 압축을 풀고 `mountia-ax` 폴더에서 다음을 실행합니다. 추가 패키지나 API 키는 필요 없습니다.

```
python stock_ax.py
python stock_ax.py --routes data/routes-high-cost.csv
python -m unittest discover -s tests -v
```

첫 시나리오는 C점에서 A점으로 4장 이동을 제안하며 사람이 판단할 때까지 ‘승인 대기’입니다. 두 번째는 이동비가 높아 ‘보류’입니다. AI 역할을 시연하려면 압축 안의 README를 따라 같은 폴더에서 Codex 또는 Claude Code를 여세요. Python 3회 실행 결과와 테스트 8개를 확인했고, 실제 모델 두 역할의 연결 실행은 별도로 검증하지 않았습니다.

압축을 풀지 않고 이 저장소에서 받은 루트 파일만 실행할 때는 `python stock_ax.py --stores stores.csv --routes routes.csv`를 사용하세요.
