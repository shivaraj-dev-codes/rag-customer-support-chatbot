import os
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
import tempfile

def process_uploaded_files(uploaded_files):
    """Process uploaded PDF and TXT files, chunk them, and return documents."""
    all_documents = []
    
    # Configure chunking
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        length_function=len,
    )
    
    for uploaded_file in uploaded_files:
        # Create a temporary file to save the uploaded content
        with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_file.name.split('.')[-1]}") as temp_file:
            temp_file.write(uploaded_file.getvalue())
            temp_path = temp_file.name
            
        try:
            # Load based on file type
            if uploaded_file.name.endswith(".pdf"):
                loader = PyPDFLoader(temp_path)
                docs = loader.load()
            elif uploaded_file.name.endswith(".txt"):
                loader = TextLoader(temp_path)
                docs = loader.load()
            else:
                continue # Skip unsupported formats
                
            # Add metadata about source
            for doc in docs:
                doc.metadata["source"] = uploaded_file.name
                
            # Split into chunks
            chunks = text_splitter.split_documents(docs)
            all_documents.extend(chunks)
            
        finally:
            # Clean up temp file
            if os.path.exists(temp_path):
                os.remove(temp_path)
                
    return all_documents
