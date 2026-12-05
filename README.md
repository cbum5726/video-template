# 뉴스 해설형 영상 템플릿

## 작업 흐름
1. 원고(텍스트)를 Claude에게 전달
2. Claude가 원고를 장면으로 나눠 `projects/<이름>/scenes.yaml` 작성
   - 자료화면(A형) 약 40% : 인포그래픽(B형) 약 60%, 번갈아 배치
3. 자료화면용 사진/영상을 `projects/<이름>/media/` 에 넣음 (없으면 자리표시 화면)
4. `python3 make_video.py projects/<이름>/scenes.yaml` → `projects/<이름>/output.mp4`
   - 일부 장면만 미리보기: `--only 2,3`

## 장면 종류
### A형 footage (자료화면 + 왼쪽 흰 라벨)
```yaml
- type: footage
  media: wallstreet.jpg          # 사진(켄번스 줌) 또는 mp4
  labels: ["美 국채금리", "**6%**를 향해 폭등"]
  narration: 여러분. 미국 금리가 6%를 향해 치솟고 있습니다.
```
### A형-2 헤드라인 (자료화면 + 가운데 흰 헤드라인 카드, 부제는 두 번째 문장에 등장)
```yaml
- type: footage
  search: convenience store      # 픽사베이 자동 검색 (PIXABAY_API_KEY)
  pixabay_id: 31960              # (선택) 픽사베이 영상 번호 직접 지정
  headline: {tag: 롯데슈퍼, title: "동네에서 사라지는 [롯데슈퍼]", sub: 부제}
  narration: ...
```
### B형 info (베이지 배경 + 제목 + 흰 패널 속 카드)
```yaml
- type: info
  kicker: 텅 빈 밤 시장            # 작은 회색 머리말
  title: 사는 사람은 없는데 [공매도]는 쉬워졌다
  rows:                            # 한 줄에 카드 여러 개 가능
    - - {type: dark, icon: "🌙", caption: 미국 시간 밤 9시~새벽 4시}
      - {type: donut, value: 1, center: "1%↓", label: 밤 거래 비중, lines: [전체의 1%도 안 돼, 그 절반은 딱 10개 종목]}
  narration: ...
```
카드는 문장이 시작될 때마다 하나씩 나타남 (`reveal: [0, 2]` 로 문장 번호 지정 가능).

### 카드 종류
| type | 내용 |
|---|---|
| dark | 남색 카드 + 아이콘 + 설명 |
| donut | 도넛 비율 + 설명 줄 (마지막 줄 빨강) |
| quote | 인용 박스 (빨간 왼쪽 띠, 출처) |
| line | 꺾은선 (invert: 순위, highlight, callout) |
| bar | 막대 (highlight 빨강) |
| big | 큰 숫자 |
| compare | 전 → 후 비교 |
| list | 번호 목록 |
| timeline | 연표 |
| callout / text | 강조 박스 / 일반 텍스트 카드 |
| stat | 달력형 숫자 카드 (head 빨간 머리, value, foot) |
| entity | 아이콘 + 이름 + 파란/빨간 인용(red) + → 설명(arrow) |
| pict | 아이콘 개수 그림 (total 중 gone 개 회색 ✕) — `off` 는 YAML 예약어라 쓰지 말 것 |

API 키는 저장소 루트 `.env` (git 제외)에 `export TYPECAST_API_KEY=...`, `export PIXABAY_API_KEY=...`

## 텍스트 마크업
`[단어]` 빨강 · `**단어**` 노란 형광펜 · `\n` 줄바꿈

## 설정 (config.yaml)
TTS(타입캐스트), 읽기 교정(美→미국), 자막 크기·박스, BGM. 색/폰트는 `templates.py`의 THEME.
