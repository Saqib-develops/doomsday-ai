import json 
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceBgeEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

def load_articles(json_path):
    print("Loading filtered Wikipedia articles...")
    with open(json_path, 'r', encoding='utf-8') as f:
        articles = json.load(f)
    print(f"Loaded {len(articles)} articles")
    return articles 

def chunk_articles(articles):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size = 500,
        chunk_overlap =50
    )
    all_chunks = []
    for article in articles:
        doc = Document(
            page_content = article['text'],
            metadata = {"title": article['title'], "source": "wikipedia"}
        )
        chunks = splitter.split_documents([doc])
        all_chunks.extend(chunks)
    print(f"Total Wikipedia chunks created: {len(all_chunks)}")
    return all_chunks

def merge_into_existing_index(chunks, index_path):
    print("loading embedding model...")
    embedding_model = HuggingFaceBgeEmbeddings(
        model_name = "all-miniLM-L6-v2",
        model_kwargs = {"device": "cuda"}
    )

    print("Loading existing FAISS index...")
    db = FAISS.load_local(
        index_path,
        embedding_model,
        allow_dangerous_deserialization=True
    )

    print("Embedding wikipedia chunks are merging...")
    print("This will take 10-20 minutes, don't close terminal...")

    wiki_db = FAISS.from_documents(chunks, embedding_model)
    db.merge_from(wiki_db)

    db.save_local(index_path)
    print("\nMerge complete! Index saved.")

if __name__ == "__main__":
    articles = load_articles("../wiki/filtered_articles.json")
    chunks = chunk_articles(articles)
    merge_into_existing_index(chunks, "../index/faiss_index")

    
