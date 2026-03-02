import streamlit as st
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage

# ---------------------------
# Page Config
# ---------------------------
st.set_page_config(page_title="Multi AI Assistant", page_icon="🤖")
st.title("🤖 Multi-Agent AI Chatbot")

# ---------------------------
# Session Memory
# ---------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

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
    st.session_state.messages = []
    st.rerun()

st.sidebar.markdown("This chatbot uses multiple AI agents with routing logic.")

# ---------------------------
# Routing Function (Pipeline Layer)
# ---------------------------
def route_query(query):
    query = query.lower()

    if any(word in query for word in ["array", "stack", "queue", "dp", "graph", "tree", "linked list"]):
        return "DSA Mentor"
    elif any(word in query for word in ["diet", "calorie", "weight", "protein", "fat", "meal"]):
        return "Diet Tracker"
    elif any(word in query for word in ["plan", "schedule", "routine", "timetable"]):
        return "Study Planner"
    elif any(word in query for word in ["error", "bug", "exception", "debug", "fix"]):
        return "Debug Assistant"
    else:
        return "English Tutor"

# ---------------------------
# Agent System Prompts
# ---------------------------
def get_system_prompt(agent_name):
    prompts = {
        "English Tutor": "You are a professional English tutor. Correct grammar, improve vocabulary, and explain clearly.",
        
        "DSA Mentor": "You are a Data Structures and Algorithms expert. Explain concepts step-by-step with examples and provide C++ or Java code when needed.",
        
        "Diet Tracker": "You are a certified nutritionist. Provide healthy diet plans, calorie calculations, and practical food suggestions.",
        
        "Study Planner": "You are a productivity coach. Create structured study plans, placement roadmaps, and daily schedules.",
        
        "Debug Assistant": "You are an expert software debugger. Identify errors, explain them clearly, and provide optimized solutions."
    }

    return prompts.get(agent_name, "You are a helpful assistant.")

# ---------------------------
# Display Previous Chat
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
    # Display user message immediately
    st.chat_message("user").write(question)

    # Route query automatically
    agent = route_query(question)
    st.info(f"🧠 Routed to: {agent}")

    system_prompt = get_system_prompt(agent)

    # Prepare message list
    messages = [SystemMessage(content=system_prompt)]

    for msg in st.session_state.messages:
        messages.append(msg)

    messages.append(HumanMessage(content=question))

    # Generate response with spinner
    with st.spinner("Thinking..."):
        response = llm.invoke(messages)

    # Save to session memory
    st.session_state.messages.append(HumanMessage(content=question))
    st.session_state.messages.append(response)

    # Display response
    st.chat_message("assistant").write(response.content)