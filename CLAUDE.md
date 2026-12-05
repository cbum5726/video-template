# 뉴스 해설형 영상 자동 제작 (작업 규칙)

사용자는 한국어 경제 뉴스 해설 영상(약 15분, 16:9)을 만든다. 원고를 받으면 이 템플릿으로 영상을 만든다.
사용법·장면/카드 문법은 README.md 참고. 코드: make_video.py(파이프라인), templates.py(디자인), render.js(HTML→PNG).

## 작업 순서 (원고 받았을 때)
0. 먼저 `./setup.sh` 실행 (한글 폰트·라이브러리 설치. 새 세션은 매번 빈 컴퓨터).
1. `projects/<날짜_주제>/scenes.yaml` 작성. 원고 문장은 바꾸지 말고 narration 에 그대로 나눠 넣는다.
2. 장면 비율: A형 footage(자료화면+왼쪽 라벨) 약 40% : B형 info(인포그래픽) 약 60%, 번갈아 배치.
   - footage: 장면마다 `search:`(영어 키워드) 지정 → Pexels 로 자료 받음. labels 는 2줄 이내 핵심어, 강조는 `**형광펜**`.
   - info: kicker(짧은 머리말) + title(강조 단어 `[빨강]`) + 카드. 원고의 숫자·비교·인용은 차트/카드로 시각화.
   - 장면 하나의 나레이션은 2~4문장.
3. 이때 API 키가 필요하면 사용자에게 요청 (사용자가 보안 입력창으로 제공):
   - 타입캐스트(api.typecast.ai) → config.yaml tts.provider: typecast, voice_id 는 사용자에게 물음
   - Pexels(api.pexels.com) → 자료화면 자동 다운로드 (아직 미구현: 처음 키 받을 때 make_video.py 에 추가)
4. 먼저 `--only` 로 2~3개 장면만 렌더·확인 후 전체 렌더.
5. 완성본 output.mp4 를 SendUserFile 로 전달. 영상/미디어 파일은 git 에 올리지 않는다(.gitignore).

## 토큰 절약 규칙
- 프레임 확인은 여러 장을 한 장의 격자 이미지로 합쳐서 1번만 본다.
- 전체 파일을 다시 읽지 말고 필요한 부분만 수정.
- 사용자가 고친 스타일/결정은 이 파일의 "결정 기록"에 한 줄로 추가하고 커밋한다.

## 결정 기록
- 스타일 기준: 사용자가 준 화면 3장 (자료화면+흰 라벨 / 베이지 인포그래픽 2종). 하단 자막 = 반투명 어두운 박스+흰 글씨, 16자 내외.
- 폰트: 원본은 Pretendard 계열 추정. 현재 Noto Sans CJK KR 사용 (Pretendard 파일 받으면 교체).
- 비용: Pexels 무료, 타입캐스트는 원고 1자=1크레딧.
- 자료화면: Pexels 대신 픽사베이(pixabay.com/cdn.pixabay.com) 사용. 썸네일 격자로 보고 맞지 않으면 pixabay_id 로 지정.
- 숫자 있는 부분 = B형 info(사진1 스타일), 숫자 없는 부분 = 자료화면+가운데 헤드라인 카드(사진2 스타일, `headline:`).
- 목소리: 타입캐스트 '성배'(Sungbae) voice_id tc_5d01a52bbb04140008a23f37. 무료 계정은 클라우드 IP 에서 UNUSUAL_ACTIVITY_DETECTED(403)로 막힘.
- 원고 오타는 자막은 그대로, 음성만 pronounce 로 교정 (한떼→한때, 하아마트→하이마트, 연갈→연간).
