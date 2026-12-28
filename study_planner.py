
import streamlit as st
import os

from langchain_openai import ChatOpenAI
from langchain.tools import tool 
from langchain.agents import create_agent


os.environ['OPENAI_API_KEY'] = ""

st.title("Study Planner")

llm = ChatOpenAI(model = "gpt-4o-mini", temperature=0)

@tool
def create_task(goal:str) -> str :
    """ create a sub task for the goal given """
    tasks = [
           'give a basic idea of the topic',
            'give a small example of the topic',
            'give an analogy of the topic'
    ]
    return "\n".join ( f"{i+1}.{task}" for i , task in enumerate(tasks) )

tools = [create_task]

agent =  create_agent(model = llm, tools = tools  ,
                      system_prompt="""
                            you are a intelligent study planner.
                            break the goal into sub-goals.
                            use the study planning tool.
                            provide a simple study plan .
                      """
                      )

st.divider()

st.subheader("What do u want to learn ?")

goal = st.text_area("Enter your learning goal", placeholder='Example: I want to learn Python' )

if st.button("Display the study plan") :
    response = agent.invoke({
                        "messages": [
                                {
                                    'role':'user',
                                    'content': goal
                                }

                        ]

    }
    )

    st.write(response['messages'][-1].content)