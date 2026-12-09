from dotenv import load_dotenv
load_dotenv()

from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from langchain_core.output_parsers import StrOutputParser
from tools import web_search , scrap_url
from langchain.agents import create_agent

llm = ChatGroq(model="openai/gpt-oss-120b",temperature=0,max_tokens=4000 , max_retries=5)

#1st agent
def build_search_agent():
    return create_agent(
        model = llm,
        tools= [web_search]
    )


def build_reader_agent():
    return create_agent(
        model = llm,
        tools=[scrap_url]
    )

writer_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an expert research writer. Use ONLY the information in the research provided. "
    "Do not add facts from your own knowledge. If something is not in the research, say it is unknown. "
    "In Sources, list only URLs that appear verbatim in the research."),
    ("human", """Write a detailed research report on the topic below.

Topic: {topic}

Research Gathered:
{research}

Structure the report as:
- Introduction
- Key Findings (minimum 3 well-explained points)
- Conclusion
- Sources (list all URLs found in the research)

Be detailed, factual and professional."""),
])

writer_chain = writer_prompt | llm | StrOutputParser()


critic_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a sharp and constructive research critic. Be honest and specific."),
    ("human", """Review the research report below and evaluate it strictly.

Report:
{report}

Respond in this exact format:

Score: X/10

Strengths:
- ...
- ...

Areas to Improve:
- ...
- ...

One line verdict:
..."""),
])


critic_chain = critic_prompt | llm | StrOutputParser()