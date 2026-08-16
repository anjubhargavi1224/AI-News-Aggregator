from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from tools import web_search, scrape_url
from dotenv import load_dotenv
load_dotenv()

#Creating A Large Language Model [LLM]
#Model: gtp-4o-mini, Temperature: 0 (Deterministic Output)

llm = ChatOpenAI(model = "gpt-4o-mini", temperature=0)

#First Agent Creation Using LangChain's create_agent function with the LLM, Tools, and Prompt Template

def build_search_agent():
    return create_agent(
        model = llm, 
        tools = [web_search]
        #Create agent function call with mdel and tools as the parameters (This helps the agent to know that it is a agent and has to extract the information from the tools provided to it for the task at hand)
    )

#Second Agent Creation Using LangChain's create_agent function with the LLM, Tools, and Prompt Template

def build_reader_agent():
    return create_agent(
        model = llm, 
        tools = [scrape_url]
        #Create agent function call with mdel and tools as the parameters (This helps the agent to know that it is a agent and has to extract the information from the tools provided to it for the task at hand)
    )


#writer chain

writer_prompt = ChatPromptTemplate.from_messages([
    ("system", "you are an expert research writer. Write clear, structured and concise research papers on the topic provided. Use the information provided to you to write the paper. Do not make up any information. If you do not have enough information, say 'I do not have enough information to write a research paper on this topic.'"),
    ("human", """Write a detailed research report on the topic below.

    Topic: {topic}

    Research Gathered: {research}

    Structure the report as:
    - Introduction
    - Key Findings (minimum 3 well-researched points)
    - Conclusion
    - Sources (list all URLs found in the research)

    Be detailed, factual, and ensure the report is well-organized. Use proper citations for any sources referenced.
    """),
])

writer_chain = writer_prompt | llm | StrOutputParser()

#Critic_Chain

critic_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a research critic. Your task is to evaluate the quality, accuracy, and depth of research papers. Provide constructive feedback and suggestions for improvement."),
    ("human", """Critique the following research report and evaluate it strictly.

    Report: {report}

    Please provide:
    - Strengths: Highlight the strong points of the paper.
    - Weaknesses: Identify areas that lack depth, clarity, or accuracy.
    - Suggestions for Improvement: Offer actionable advice to enhance the paper's quality.
    - Score: Rate the paper on a scale of 1 to 10, with 10 being excellent and 1 being poor.

    Ensure your critique is thorough, objective, and provides clear guidance for improvement.
    """),
])

critic_chain = critic_prompt | llm | StrOutputParser()

