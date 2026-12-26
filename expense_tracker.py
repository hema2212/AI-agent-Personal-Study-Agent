import sqlite3
import os

from langchain.tools import tool
from langchain.agents import  create_agent
from langchain_openai import ChatOpenAI


os.environ['OPENAI_API_KEY'] = " "

conn = sqlite3.connect('expenses.db')
cursor = conn.cursor()

cursor.execute("""
            create table if not exists expenses(
                    id integer primary key autoincrement,
                    category text,
                    amount float
            )
            """)

conn.commit()
conn.close()

@tool
def save_expenses(category:str , amt:float)-> str:
    """save the item in the table with category and amount given"""
    conn = sqlite3.connect('expenses.db')
    cursor = conn.cursor()
    cursor.execute(
           " insert into expenses(category,amount) values(?,?)",(category,amt)
                    )

    conn.commit()
    conn.close()
    return f"{category} saved successfully with amount {amt}"

@tool
def view_expenses():
    """show all the recorded expenses"""
    conn = sqlite3.connect('expenses.db')
    cursor = conn.cursor()

    cursor.execute("select category, amount from expenses")
    records = cursor.fetchall()

    conn.close()
    return records

@tool
def calculate_total():
    """calculate the amount of all the items in the table"""
    conn = sqlite3.connect('expenses.db')
    cursor = conn.cursor()

    cursor.execute(
        "select sum(amount) from expenses"
    )

    total = cursor.fetchone()[0]
    conn.close()
    return f"total expense is {total}"

tools = [save_expenses,view_expenses,calculate_total]

llm = ChatOpenAI(model = "gpt-4o-mini", temperature=0.1)

agent = create_agent(
        model = llm, tools = tools, system_prompt='u r a helpful expense tracking assistant'
            )

while True:
    question = input("\n You: ")
    if question.lower() == 'exit':
            break
    response = agent.invoke(
         {
              "messages":[{'role':'user', 'content':question}]
         }
    )

    print(response['messages'][-1].content)