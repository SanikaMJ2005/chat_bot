import os
import streamlit as st
from azure.ai.inference import ChatCompletionsClient
from azure.ai.inference.models import SystemMessage, UserMessage, AssistantMessage
from azure.core.credentials import AzureKeyCredential

# Page configuration
st.set_page_config(page_title="AI Chatbot", page_icon="🤖", layout="centered")

# Custom CSS for better aesthetics
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #1e1e2f 0%, #2d2d44 100%);
        color: #ffffff;
    }
    .stTextInput > div > div > input {
        background-color: #3d3d5c;
        color: white;
        border-radius: 10px;
    }
    .stChatMessage {
        border-radius: 15px;
        margin-bottom: 10px;
    }
</style>
""", unsafe_allow_html=True)

st.title("🤖 Interactive AI Chatbot")
st.caption("Powered by GPT-4o-mini via GitHub Models")

# Initialize Azure AI Client
endpoint = "https://models.github.ai/inference"
model_name = "gpt-4o-mini"
token = os.environ.get("GITHUB_TOKEN")

if not token:
    st.error("Missing GITHUB_TOKEN environment variable.")
    st.stop()

client = ChatCompletionsClient(
    endpoint=endpoint,
    credential=AzureKeyCredential(token),
)

# Initialize conversation history in session state
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": "You are a helpful and concise assistant."}
    ]

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    if message["role"] == "system":
        continue
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# React to user input
if prompt := st.chat_input("What is on your mind?"):
    # Display user message in chat message container
    st.chat_message("user").markdown(prompt)
    
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Get assistant response
    try:
        # Prepare messages for the client
        client_messages = []
        for msg in st.session_state.messages:
            if msg["role"] == "system":
                client_messages.append(SystemMessage(msg["content"]))
            elif msg["role"] == "user":
                client_messages.append(UserMessage(msg["content"]))
            elif msg["role"] == "assistant":
                client_messages.append(AssistantMessage(msg["content"]))

        with st.spinner("🤖 Thinking..."):
            response = client.complete(
                messages=client_messages,
                temperature=1.0,
                top_p=1.0,
                max_tokens=1000,
                model=model_name
            )

            assistant_response = response.choices[0].message.content
            
        # Display assistant response in chat message container
        with st.chat_message("assistant"):
            st.markdown(assistant_response)
        
        # Add assistant response to chat history
        st.session_state.messages.append({"role": "assistant", "content": assistant_response})

    except Exception as e:
        st.error(f"Error: {e}")


