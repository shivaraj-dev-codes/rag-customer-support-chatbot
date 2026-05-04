import os
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from src.rag.vectorstore import get_pinecone_index

def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

def get_rag_chain():
    vectorstore = get_pinecone_index()
    if not vectorstore:
        return None
        
    retriever = vectorstore.as_retriever(search_kwargs={"k": 4})
    
    openai_api_key = os.environ.get("OPENAI_WORKSHOP_API_KEY")
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        api_key=openai_api_key,
        temperature=0.2
    )
    
    template = """You are a helpful customer support assistant. Answer the user's question based ONLY on the following context.
    If you cannot find the answer in the context, say "I don't have information about that in my knowledge base."
    
    Context:
    {context}
    
    Question: {question}
    
    Answer:"""
    
    prompt = ChatPromptTemplate.from_template(template)
    
    rag_chain = (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )
    
    return rag_chain

def answer_query(query: str) -> str:
    chain = get_rag_chain()
    if not chain:
        return "System error: RAG pipeline not configured."
    return chain.invoke(query)
