import os
import streamlit as st
from pinecone import Pinecone
from langchain_pinecone import PineconeVectorStore
from langchain_openai import OpenAIEmbeddings

@st.cache_resource
def get_pinecone_index():
    """Initialize and return the Pinecone vector store index."""
    pinecone_api_key = os.environ.get("PINECONE_API_KEY")
    index_name = os.environ.get("PINECONE_INDEX_NAME")
    
    if not pinecone_api_key or not index_name:
        return None
        
    pc = Pinecone(api_key=pinecone_api_key)
    
    # Use OpenAI embeddings
    openai_api_key = os.environ.get("OPENAI_WORKSHOP_API_KEY")
    
    embeddings = OpenAIEmbeddings(
        openai_api_key=openai_api_key,
        model="text-embedding-3-small"
    )
    
    vectorstore = PineconeVectorStore(
        index_name=index_name,
        embedding=embeddings,
        pinecone_api_key=pinecone_api_key
    )
    
    return vectorstore

def add_documents_to_pinecone(documents):
    """Add documents to Pinecone vector store."""
    vectorstore = get_pinecone_index()
    if not vectorstore:
        raise ValueError("Pinecone configuration is missing.")
        
    vectorstore.add_documents(documents)
    return len(documents)
