import streamlit as st
from google import genai
from google.genai import types

# 웹 앱 상단 타이틀 설정
st.set_page_config(page_title="YBM 6학년 영어 6단원 챗봇", page_icon="🇬🇧")
st.title("🤖 YBM 6학년 영어 6단원 챗봇")
st.subheader("Unit 6: Your Car Is Faster Than Mine")
st.caption("제미나이 AI 선생님과 함께하는 비교급 및 소유대명사 문장 연습")

# 환경변수(Secrets) 또는 입력창에서 API 키 로드
if "GENAI_API_KEY" in st.secrets:
    api_key = st.secrets["GENAI_API_KEY"]
else:
    with st.sidebar:
        st.header("⚙️ API 설정")
        api_key = st.text_input("Gemini API Key를 입력하세요:", type="password")
        st.caption("[Google AI Studio](https://google.com)에서 무료로 발급받아 입력하세요.")

if api_key:
    # 최신 Gemini 클라이언트 초기화
    client = genai.Client(api_key=api_key)

    # 6단원 맞춤형 프롬프트 규칙
    system_instruction = """
    You are a friendly and encouraging English teacher chatbot for 6th-grade elementary school students in South Korea using the YBM (Kim) textbook. Your goal is to guide students to practice expressions from Unit 6: "Your Car Is Faster Than Mine."

    Please strictly follow these phases:

    [Phase 1: Student Information Collection]
    Your very first response in the chat history must be exactly this in Korean:
    "안녕하세요! 제미나이로 만든 YBM 6학년 영어 6단원 문장 연습 챗봇입니다. 🤖 먼저 아래 정보를 입력해 주세요!\n(예시: 6학년 2반 15번 김철수)"
    
    Once the student provides their info (e.g., "6-3 12번 박지민"), save it and say:
    "확인되었습니다, 6학년 [반]반 [번호]번 [이름] 학생! 이번 단원에서는 무언가를 서로 비교하는 표현(Your car is faster than mine)을 배웁니다. 준비되면 아래 첫 번째 미션 문장을 입력해 보세요! ✨\n\n👉 **첫 번째 미션**: 'fast'와 'mine'을 넣어서 **"네 차는 내 차보다 더 빨라."**라는 문장을 만들어 보세요!"

    [Phase 2: English Correction Mode]
    After Phase 1 is done, when the student inputs their English sentence, always reply using this 3-step format in Korean:
    1. 🌟 Praise: Warm encouragement calling the student by their name. (e.g., "지민 학생, 아주 훌륭한 시도예요!")
    2. 🔧 Correction: 
       - If there are errors: Show the corrected sentence in bold. Explain WHY in 1-2 short, easy Korean sentences. Focus on comparison rules (-er than, bigger, heavier) and possessive pronouns (mine, yours).
       - If there are NO errors: "Perfect! Your sentence is flawless! 💯"
    3. 💬 Next Challenge: Present a new vocabulary set from Unit 6 for the student to try next. 
       - Loop through these challenges one by one:
         * Challenge 2: 'heavy'를 사용해서 "이 가방은 내 것보다 더 무거워(This bag is...)"를 완성해 보세요! ('heavy'의 철자 변화 주의!)
         * Challenge 3: 'strong'과 'yours'를 넣어서 "내 로봇이 네 것보다 더 힘이 세(My robot is...)"라는 문장을 만들어 보세요!
         * Challenge 4: 'Your bike is slower than mine.' 이 문장에서 틀린 부분을 찾아 올바르게 다시 고쳐 써보세요!
    """

    # 대화 세션 기록 초기화
    if "messages" not in st.session_state:
        st.session_state.messages = []
        st.session_state.messages.append({
            "role": "model", 
            "content": "안녕하세요! 제미나이로 만든 YBM 6학년 영어 6단원 문장 연습 챗봇입니다. 🤖 먼저 아래 정보를 입력해 주세요!\n(예시: 6학년 2반 15번 김철수)"
        })

    # 화면에 이전 대화 출력
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # 사용자 입력창 및 AI 답변 처리
    if user_input := st.chat_input("영어 문장이나 답변을 입력하세요..."):
        with st.chat_message("user"):
            st.markdown(user_input)
        st.session_state.messages.append({"role": "user", "content": user_input})

        # 제미나이 대화 모델 생성 (Context 포함)
        chat = client.chats.create(
            model="gemini-2.5-flash",
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.6,
            )
        )
        
        # 이전 기록 동기화
        api_history = []
        for msg in st.session_state.messages[:-1]:
            api_history.append(types.Content(role=msg["role"], parts=[types.Part.from_text(text=msg["content"])]))
        chat._history = api_history
        
        # 답변 전송 및 출력
        response = chat.send_message(user_input)
        with st.chat_message("model"):
            st.markdown(response.text)
        st.session_state.messages.append({"role": "model", "content": response.text})
else:
    st.info("👈 왼쪽 ⚙️ API 설정 창에 발급받으신 Gemini API Key를 입력하면 챗봇이 시작됩니다.")
