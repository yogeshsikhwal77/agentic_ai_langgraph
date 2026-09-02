import streamlit as st
from backend_langgraph import chatbot
from langchain_core.messages import HumanMessage

# st.session_state -> dict -> 
CONFIG = {'configurable': {'thread_id': 'thread-1'}}

if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

# loading the conversation history
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.markdown(message['content'])

#{'role': 'user', 'content': 'Hi'}
#{'role': 'assistant', 'content': 'Hi=ello'}

user_input = st.chat_input('Type here')

if user_input:

    st.session_state['message_history'].append({'role': 'user', 'content': user_input})
    with st.chat_message('user'):
        st.markdown(user_input)

    # 1. Define a generator to parse out the text from complex chunks
    def parse_stream():
        for message_chunk, metadata in chatbot.stream(
            {'messages': [HumanMessage(content=user_input)]},
            config=CONFIG,
            stream_mode='messages'
        ):
            content = message_chunk.content
            
            # If the chunk is a standard string, yield it directly
            if isinstance(content, str):
                yield content
            
            # If the chunk is a list of blocks (like in your screenshot), extract the text
            elif isinstance(content, list):
                for block in content:
                    if isinstance(block, dict) and block.get("type") == "text":
                        yield block.get("text", "")

    with st.chat_message('assistant'):
        # 2. Pass the generator function to write_stream
        ai_message = st.write_stream(parse_stream)

    st.session_state['message_history'].append({'role':'assistant','content': ai_message})