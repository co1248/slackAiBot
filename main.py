import os
import asyncio
from dotenv import load_dotenv
from slack_bolt.app.async_app import AsyncApp
from slack_bolt.adapter.socket_mode.async_handler import AsyncSocketModeHandler
import google.generativeai as genai

# .env 파일 로드
load_dotenv()

# 환경 변수 확인
SLACK_BOT_TOKEN = os.environ.get("SLACK_BOT_TOKEN")
SLACK_APP_TOKEN = os.environ.get("SLACK_APP_TOKEN")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

print(f"DEBUG: SLACK_BOT_TOKEN 로드 여부: {bool(SLACK_BOT_TOKEN)} ({SLACK_BOT_TOKEN[:10] if SLACK_BOT_TOKEN else 'None'}...)")
print(f"DEBUG: SLACK_APP_TOKEN 로드 여부: {bool(SLACK_APP_TOKEN)} ({SLACK_APP_TOKEN[:10] if SLACK_APP_TOKEN else 'None'}...)")
print(f"DEBUG: GEMINI_API_KEY 로드 여부: {bool(GEMINI_API_KEY)} ({GEMINI_API_KEY[:10] if GEMINI_API_KEY else 'None'}...)")

# Gemini 설정
genai.configure(api_key=GEMINI_API_KEY)

# 지식 파일 읽기
def load_knowledge():
    try:
        with open("config/knowledge.txt", "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        print("경고: config/knowledge.txt 파일을 찾을 수 없습니다.")
        return ""

knowledge_base = load_knowledge()

# 시스템 프롬프트 설정
SYSTEM_PROMPT = f"""
당신은 사내 지식 검색 AI 조수입니다.
아래 제공된 [사내 지식 정보]를 기반으로 사용자의 질문에 답변하세요.

[사내 지식 정보]
{knowledge_base}

[답변 규칙]
1. 반드시 제공된 사내 지식 정보만을 바탕으로 답변하세요.
2. 정보에 없는 내용에 대해서는 절대 추측하지 말고 "해당 정보가 없습니다"라고만 답변하세요.
3. 답변은 친절하고 정중한 한국어로 작성하세요.
4. 멀티턴 대화가 가능하므로 이전 대화 맥락을 고려하세요.
"""

# 모델 초기화 (gemini-flash-latest)
model = genai.GenerativeModel(
    model_name="models/gemini-flash-latest",
    system_instruction=SYSTEM_PROMPT
)

# 대화 히스토리 저장소 (메모리상에 저장 - 실제 서비스 시 DB 또는 캐시 권장)
chat_sessions = {}

# 슬랙 앱 초기화
app = AsyncApp(token=SLACK_BOT_TOKEN)

@app.event("app_mention")
async def handle_mentions(event, say, logger):
    print(f"DEBUG: 이벤트 수신! - {event}")
    user_id = event.get("user")
    channel_id = event.get("channel")
    thread_ts = event.get("thread_ts") or event.get("ts")
    text = event.get("text")
    
    # 멘션 부분 제거 (@Bot이름 질문 -> 질문)
    cleaned_text = text.split(">")[-1].strip()
    print(f"DEBUG: 정제된 질문 - {cleaned_text}")
    
    if not cleaned_text:
        await say(text="질문을 입력해주세요!", thread_ts=thread_ts)
        return

    # 세션 키 생성 (채널별 또는 스레드별로 관리 가능, 여기서는 채널 기준)
    session_key = f"{channel_id}"
    
    if session_key not in chat_sessions:
        print(f"DEBUG: 새로운 세션 생성 - {session_key}")
        chat_sessions[session_key] = model.start_chat(history=[])

    session = chat_sessions[session_key]

    try:
        print("DEBUG: Gemini에게 요청 중...")
        # Gemini에게 질문 전달
        response = await asyncio.to_thread(session.send_message, cleaned_text)
        print(f"DEBUG: Gemini 응답 수신 - {response.text}")
        
        # 답변 전송
        await say(text=response.text, thread_ts=thread_ts)
        print("DEBUG: 슬랙에 답변 전송 완료!")
        
    except Exception as e:
        print(f"DEBUG: 오류 발생 - {e}")
        logger.error(f"Error processing mention: {e}")
        await say(text="죄송합니다. 요청을 처리하는 중에 오류가 발생했습니다.", thread_ts=thread_ts)

async def main():
    print("⚡️ 슬랙 봇이 실행 중입니다! (Socket Mode)")
    handler = AsyncSocketModeHandler(app, SLACK_APP_TOKEN)
    await handler.start_async()

if __name__ == "__main__":
    asyncio.run(main())
