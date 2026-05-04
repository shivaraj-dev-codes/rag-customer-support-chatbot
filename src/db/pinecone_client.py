from pinecone import Pinecone
import os

def get_pinecone_index():
    pc = Pinecone(api_key=os.getenv("pcsk_2MGLKj_CdQFXFahUQCA4NCUHdFMH1n9QnKZvhub1WypmXzJZQbkZ8YCa1YLh5MxcsgLTL4"))
    index = pc.Index(os.getenv("https://rag-support-bot-hprt466.svc.aped-4627-b74a.pinecone.io"))
    return index