import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
import re 

pdf_dir = "../pdfs"


def clean_pdf_text(text):
    text = re.sub(r'\.{3,}', ' ', text)
    text = re.sub(r'^\s*\d+\s*$', '', text, flags=re.MULTILINE)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def load_pdfs(pdf_dir):
    all_docs=[]
    for filename in os.listdir(pdf_dir):
        if filename.endswith(".pdf"):
            print(f"Loading: {filename}")
            loader = PyPDFLoader(os.path.join(pdf_dir, filename))
            docs = loader.load()
            for doc in docs:
                doc.page_content = clean_pdf_text(doc.page_content)
            all_docs.extend(docs)
    print(f"\n Total pages loaded: {len(all_docs)}")
    return all_docs

def chunk_docs(docs):
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_documents(docs)
    print(f"Total chunks created: {len(chunks)}")
    return chunks


from langchain_community.embeddings import HuggingFaceBgeEmbeddings
from langchain_community.vectorstores import FAISS 

def embed_and_save(chunks):
    print("\nLoading embedding models:")
    embedding_model = HuggingFaceBgeEmbeddings(model_name = "all-miniLM-L6-v2", model_kwargs ={"device":"cuda"})

    print("Embedding chunks and building FAISS index...")
    print("This will take a few minutes, don't close terminal...")

    db = FAISS.from_documents(chunks, embedding_model)
    db.save_local("../index/faiss_index")
    print("\n FAISS index saved successfully")

if __name__ == "__main__":
    docs = load_pdfs(pdf_dir)
    chunks = chunk_docs(docs)
    print(f"\nSample chunk:\n{chunks[0].page_content}")
    embed_and_save(chunks)