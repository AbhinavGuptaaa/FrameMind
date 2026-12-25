import os
from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.runnables import RunnablePassthrough, RunnableLambda

load_dotenv()

# Initialize and return the Gemini language model
def get_llm():
    return ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite",google_api_key=os.getenv("GOOGLE_API_KEY"),temperature=0.3)


# Split the transcript into smaller overlapping text chunks
def split_transcript(transcript: str) -> list:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=3000,
        chunk_overlap=200
    )

    return splitter.split_text(transcript)