import streamlit as st
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from supabase import create_client

# ---------------------------
# Page Config
# ---------------------------
st.set_page_config(page_title="Multi AI Assistant", page_icon="🤖")
st.title("🤖 Multi-Agent AI Chatbot")

# ---------------------------
# Supabase Connection
# ---------------------------
SUPABASE_URL = st.secrets["SUPABASE_URL"]
SUPABASE_KEY = st.secrets["SUPABASE_KEY"]

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

# 🔍 DEBUG: Check connection
try:
    test_conn = supabase.table("chats").select("*").limit(1).execute()
    st.sidebar.success("✅ Supabase Connected")
    st.sidebar.write(test_conn)
except Exception as e:
    st.sidebar.error(f"❌ Supabase Connection Error: {e}")

# ---------------------------
# Session Memory (Load from Supabase)
# ---------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

    try:
        response = supabase.table("chats").select("*").order("id").execute()
        st.sidebar.write("Loaded rows:", response.data)

        for row in response.data:
            if row["role"] == "user":
                st.session_state.messages.append(HumanMessage(content=row["content"]))
            else:
                st.session_state.messages.append(SystemMessage(content=row["content"]))

    except Exception as e:
        st.sidebar.error(f"Load Error: {e}")

# ---------------------------
# Initialize LLM
# ---------------------------
llm = ChatGroq(
    model="llama-3.1-8b-instant",
    api_key=st.secrets["GROQ_API_KEY"]
)

# ---------------------------
# Sidebar Controls
# ---------------------------
st.sidebar.title("⚙️ Controls")

if st.sidebar.button("🗑 Clear Chat"):
    try:
        delete_result = supabase.table("chats").delete().neq("id", 0).execute()
        st.sidebar.write("Delete result:", delete_result)
        st.session_state.messages = []
        st.rerun()
    except Exception as e:
        st.sidebar.error(f"Delete Error: {e}")

# ---------------------------
# Routing Function
# ---------------------------
def route_query(query):
    query = query.lower()

    if any(word in query for word in ["array", "stack", "queue", "dp", "graph", "tree"]):
        return "DSA Mentor"
    elif any(word in query for word in ["diet", "calorie", "weight", "protein"]):
        return "Diet Tracker"
    elif any(word in query for word in ["plan", "schedule", "routine"]):
        return "Study Planner"
    elif any(word in query for word in ["error", "bug", "exception", "debug"]):
        return "Debug Assistant"
    else:
        return "English Tutor"

# ---------------------------
# Agent Prompts
# ---------------------------
def get_system_prompt(agent_name):
    prompts = {
        "English Tutor": "You are a professional English tutor.",
        "DSA Mentor": "You are a Data Structures and Algorithms expert.",
        "Diet Tracker": "You are a certified nutritionist.",
        "Study Planner": "You are a productivity coach.",
        "Debug Assistant": "You are an expert software debugger."
    }
    return prompts.get(agent_name, "You are a helpful assistant.")

# ---------------------------
# Display Previous Messages
# ---------------------------
for msg in st.session_state.messages:
    if isinstance(msg, HumanMessage):
        st.chat_message("user").write(msg.content)
    else:
        st.chat_message("assistant").write(msg.content)

# ---------------------------
# Chat Input
# ---------------------------
question = st.chat_input("Ask anything...")

if question:

    st.chat_message("user").write(question)

    agent = route_query(question)
    st.info(f"🧠 Routed to: {agent}")

    system_prompt = get_system_prompt(agent)

    messages = [SystemMessage(content=system_prompt)]

    for msg in st.session_state.messages:
        messages.append(msg)

    messages.append(HumanMessage(content=question))

    with st.spinner("Thinking..."):
        response = llm.invoke(messages)

    # Save in session
    st.session_state.messages.append(HumanMessage(content=question))
    st.session_state.messages.append(response)

    # 🔍 DEBUG INSERT
    try:
        result_user = supabase.table("chats").insert({
            "role": "user",
            "content": question
        }).execute()

        result_ai = supabase.table("chats").insert({
            "role": "assistant",
            "content": response.content
        }).execute()

        st.write("User Insert Result:", result_user)
        st.write("AI Insert Result:", result_ai)

    except Exception as e:
        st.error(f"Insert Error: {e}")

    st.chat_message("assistant").write(response.content)