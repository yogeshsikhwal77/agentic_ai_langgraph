import streamlit as st
from backend_langgraph import chatbot
from langchain_core.messages import HumanMessage,AIMessage
import uuid

def generate_thread_id():
    thread_id = uuid.uuid4()
    return str(thread_id)

def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)

def reset_chat():
    thread_id =generate_thread_id() 
    st.session_state['thread_id'] = thread_id
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history'] = []

def load_conversation(thread_id):
    state = chatbot.get_state(config={'configurable': {'thread_id': thread_id}})

    return state.values.get('messages',[])

def extract_text(content):
    if isinstance(content, str):
        return content
    elif isinstance(content, list):
        # Extract text if the content is a list of blocks
        text_parts = []
        for block in content:
            if isinstance(block, dict) and block.get("type") == "text":
                text_parts.append(block.get("text", ""))
        return "".join(text_parts)
    return str(content)


if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()

if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = []

add_thread(st.session_state['thread_id'])

# loading the conversation history


#{'role': 'user', 'content': 'Hi'}
#{'role': 'assistant', 'content': 'Hi=ello'}

#____________________SIDEBAR UI______________________________

st.sidebar.title('MY Chatbot')

if st.sidebar.button('New Chat'):
    reset_chat()
    

st.sidebar.header("My chat")

for thread_id in st.session_state['chat_threads'][::-1]:
    if st.sidebar.button(str(thread_id)):
        st.session_state['thread_id'] = thread_id
        messages = load_conversation(thread_id)

        temp_messages = []

        for msg in messages:
            if isinstance(msg, HumanMessage):
                role='user'
            else:
                role='assistant'

            parsed_content = extract_text(msg.content)
            temp_messages.append({'role': role, 'content': parsed_content})

        st.session_state['message_history'] = temp_messages

for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])

user_input = st.chat_input('Type here')

if user_input:

    st.session_state['message_history'].append({'role': 'user', 'content': user_input})
    with st.chat_message('user'):
        st.markdown(user_input)


    CONFIG = {'configurable':{'thread_id': st.session_state['thread_id']}}

    # 1. Define a generator to parse out the text from complex chunks
    def parse_stream():
        for message_chunk, metadata in chatbot.stream(
            {'messages': [HumanMessage(content=user_input)]},
            config=CONFIG,
            stream_mode='messages'
        ):
            if getattr(message_chunk, "type", "") == "ai" or getattr(message_chunk, "type", "") == "AIMessageChunk":
                content = message_chunk.content
                
                # If the chunk is a standard string, yield it directly
                if isinstance(content, str):
                    yield content
                
                # If the chunk is a list of blocks, extract the text
                elif isinstance(content, list):
                    for block in content:
                        if isinstance(block, dict) and block.get("type") == "text":
                            yield block.get("text", "")


    with st.chat_message('assistant'):
        # 2. Pass the generator function to write_stream
        ai_message = st.write_stream(parse_stream())

    st.session_state['message_history'].append({'role':'assistant','content': ai_message})