
import os
import streamlit as st

from langchain_openai import ChatOpenAI
from langchain.tools import tool 
from langchain.agents import create_agent
from ddgs import DDGS


os.environ['OPENAI_API_KEY'] = ''

llm = ChatOpenAI(model='gpt-4o-mini', temperature=0)


@tool
def my_research_agent(query:str) -> str :
    """ for the query given, use the internet and  give the research results """

    results = DDGS().text(query  , max_results=5)
    information= ""

    for result in results:
        information += result['title'] + " " + result['body'] + " " + result['href']

    return  information  if information else "No data found"




tools = [my_research_agent]

agent = create_agent(model = llm, tools = tools , system_prompt= 
                        "You are a intelligent research agent provide the research articles "
                      )
st.title("Research Agent")

research_title = st.text_area("Enter you research area")

if st.button("Display Results ") :
    response = agent.invoke(
                {
                'messages':[{'role':'user', 'content':research_title }
                            ]         }   )

    st.write(response['messages'][-1].content)