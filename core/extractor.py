# Extract actionable items, key decisions and open questions

import os
from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableLambda

load_dotenv()





# Initialize and return the Gemini language model
def get_llm():
    return ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite",google_api_key=os.getenv("GOOGLE_API_KEY"),temperature=0.2)





# Build a reusable LangChain pipeline using a custom system prompt
def build_chain(system_prompt : str):
    llm = get_llm()
    return (
        RunnablePassthrough() | RunnableLambda(lambda x : {"text" : x}) |ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human","{text}"),
    ]) | llm |StrOutputParser()
    )