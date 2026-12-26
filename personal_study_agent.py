
# ==========================================
# PERSONAL AI STUDY ASSISTANT AGENT
# ==========================================

# 1. Import libraries

import sqlite3
import os

# from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain.tools import tool
from langchain.agents import create_agent


# 2. Load API key

# load_dotenv()

os.environ['OPENAI_API_KEY'] =" "

# 3. Create SQLite database

conn = sqlite3.connect("study_notes.db")

conn.execute("""
CREATE TABLE IF NOT EXISTS notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    topic TEXT,
    note TEXT
)
""")

conn.commit()
conn.close()


# 4. Tool 1: Save notes

@tool
def save_note(topic: str, note: str) -> str:
    """Save a learning note with its topic into the database."""

    conn = sqlite3.connect("study_notes.db")

    conn.execute(
        "INSERT INTO notes (topic, note) VALUES (?, ?)", (topic, note) )

    conn.commit()
    conn.close()

    return f"Note saved successfully for {topic}."


# 5. Tool 2: Search notes

@tool
def search_notes(topic: str) -> str:
    """Search previously saved notes using a topic."""

    conn = sqlite3.connect("study_notes.db")

    cursor = conn.execute(
        "SELECT topic, note FROM notes WHERE topic LIKE ?", (f"%{topic}%",)
    )

    results = cursor.fetchall()
    conn.close()

    if not results:
        return "No notes found."

    return "\n".join(
        [f"Topic: {t}\nNote: {n}" for t, n in results]
    )


# 6. Create LLM

llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0
)


# 7. Register tools

tools = [save_note, search_notes]


# 8. Create AI Agent

agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt="""
    You are a helpful Personal Study Assistant.

    Your responsibilities:

    1. Answer educational questions simply.
    2. When the user asks to save a note,
       use the save_note tool.
    3. When the user asks to retrieve notes, 
       use the search_notes tool.
    4. Explain answers in beginner-friendly language.
    """
)


# 9. Run the agent

print("PERSONAL AI STUDY ASSISTANT")
print("Type exit to stop.")

while True:

    user_input = input("\nYou: ")

    if user_input.lower() == "exit":
        print("Goodbye!")
        break

    response = agent.invoke({
        "messages": [
            {"role": "user", "content": user_input}
        ]
    })

    print("\nAgent:", response["messages"][-1].content)
