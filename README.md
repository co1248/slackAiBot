# Slack AI Bot (사내 지식 검색 조수)

이 프로젝트는 Python, Slack Bolt SDK, 그리고 Google Gemini API를 활용하여 사내 지식 정보를 바탕으로 답변하는 AI 슬랙 봇입니다.

## 🌟 핵심 기능
1. **사내 지식 기반 답변**: `config/knowledge.txt`에 정의된 정보만으로 답변하며, 모르는 내용은 추측하지 않습니다.
2. **멀티턴 대화 유지**: 이전 대화 맥락을 기억하여 자연스러운 대화가 가능합니다.
3. **실시간 응답**: Slack Socket Mode를 통해 서버 구축 없이 실시간 이벤트를 처리합니다.
4. **유연한 모델 설정**: 사용자의 API 환경에 맞춰 `gemini-flash-latest` 등 최신 모델을 활용합니다.

## 🛠 기술 스택
- **Language**: Python 3.14.3
- **Framework**: Slack Bolt SDK (Async Mode)
- **AI Model**: Google Gemini API (gemini-flash-latest)
- **Environment**: python-dotenv, asyncio

## 📂 폴더 구조
```text
slack-ai-bot/
├── main.py             # 봇 메인 로직 및 Gemini 연동
├── config/
│   └── knowledge.txt   # 사내 지식/정책 데이터베이스
├── .env                # 환경 변수 (토큰 및 API 키)
├── requirements.txt    # 의존성 패키지
└── README.md           # 프로젝트 가이드
```

## 🚀 실행 가이드

### 1. 환경 설정 (.env)
다음 값들을 발급받아 `.env` 파일에 저장합니다.
- `SLACK_BOT_TOKEN`: xoxb-... (Bot User OAuth Token)
- `SLACK_APP_TOKEN`: xapp-... (App-level Token with `connections:write`)
- `GEMINI_API_KEY`: Google AI Studio에서 발급받은 API 키

### 2. 설치 및 실행
```bash
# 의존성 설치
pip install -r requirements.txt

# 봇 실행
python main.py
```

## 💡 모델 관련 팁
- 계정/리전마다 사용 가능한 Gemini 모델명이 다를 수 있습니다. 
- 본 프로젝트는 가장 범용적인 `models/gemini-flash-latest`를 사용하도록 최적화되어 있습니다.
- 만약 404 에러가 발생한다면 `genai.list_models()`를 통해 사용 가능한 모델 목록을 확인할 수 있습니다.
