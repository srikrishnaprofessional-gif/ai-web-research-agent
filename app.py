import streamlit as st
from tavily import TavilyClient
from google import genai
import os
from dotenv import load_dotenv

# -----------------------------------
# LOAD ENV VARIABLES
# -----------------------------------

load_dotenv()

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# Validate API keys
if not TAVILY_API_KEY:
    st.error("TAVILY_API_KEY not found. Please add it to your .env file")
    st.stop()

if not GOOGLE_API_KEY:
    st.error("GOOGLE_API_KEY not found. Please add it to your .env file")
    st.stop()

# -----------------------------------
# INITIALIZE CLIENTS
# -----------------------------------

tavily_client = TavilyClient(api_key=TAVILY_API_KEY)

client = genai.Client(
    api_key=GOOGLE_API_KEY
)

# -----------------------------------
# STREAMLIT PAGE CONFIG
# -----------------------------------

st.set_page_config(
    page_title="AI Web Research Agent",
    page_icon="🔎",
    layout="wide"
)

st.title("🔎 AI Web Research Agent")
st.write("Ask any question and the agent will search the web and generate a research answer with sources.")

# -----------------------------------
# RESEARCH FUNCTION
# -----------------------------------

def research_agent(query):

    search_results = tavily_client.search(
        query=query,
        search_depth="advanced",
        max_results=5
    )

    context = ""
    sources = []

    for result in search_results["results"]:
        context += result["content"] + "\n\n"
        sources.append(result["url"])

    prompt = f"""
You are an AI research assistant.

Use the web research context below to answer the user's question.

Context:
{context}

Question:
{query}

Provide a clear, structured, and factual answer.
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
          contents=prompt,
    config={
        "temperature": 0.3
    }
)

    return response.text, sources


# -----------------------------------
# USER INPUT
# -----------------------------------

query = st.text_input("Enter your research question:")

if st.button("Research"):

    if query.strip() == "":
        st.warning("Please enter a question.")
    else:

        with st.spinner("🔍 Researching the web..."):

            result, sources = research_agent(query)

        st.subheader("📘 AI Research Result")
        st.write(result)

        st.subheader("🔗 Sources")

        for s in sources:
            st.write(s)