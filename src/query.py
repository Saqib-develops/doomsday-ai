from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS 
from langchain_ollama import ChatOllama
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

def load_index():
    embedding_model = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2", model_kwargs = {"device": "cuda"})
    db = FAISS.load_local("../index/faiss_index",embedding_model, allow_dangerous_deserialization=True)
    return db

def format_docs(docs):
    formatted = []
    for doc in docs:
        source = doc.metadata.get("source", "unknown")
        title = doc.metadata.get("tile", "unknown")
        formatted.append(f"[Source:{title} ({source})]\n{doc.page_content}")
    return "\n\n".join(doc.page_content for doc in docs)

prompt = PromptTemplate.from_template("""
You are doomsday AI, an offline survival assistant for disaster situations. Use ONLY the context below to answer the question.
Give a detailed, step by step answer when possible.
If the answer is not in the context, say "I don't have information on that."
Do not make up answers.                                   

Context:
{context}

Question:
{question}

Answer:
""")

def build_chain(db):
    global llm
    llm = ChatOllama(model = "llama3.2:3b", num_predict=1024, num_ctx=4096)
    retriever = db.as_retriever(
        search_kwargs={"k":5}
    )
    chain = (
        {
            "context": retriever | format_docs,
            "question": RunnablePassthrough()
        }
        | prompt
        | llm
        | StrOutputParser()
    )
    return chain

def expand_query(query, llm):
    expansion_prompt = f"""Convert this to a 5 word search query. Reply with ONLY the search query, nothing else. No explanation, no preamble.

    Input: what to do if radiation break out
    Output: radiation emergency protective action steps

    Input: how do i survive a flood
    Output: flood survival response protocol

    Original query: {query}
    Rewritten query:"""

    rewritten = llm.invoke(expansion_prompt)

    if hasattr(rewritten, 'content'):
        rewritten = rewritten.content
    rewritten = rewritten.strip().split('\n')[0]
    print(f"[Query rewritten to: {rewritten}]")
    return rewritten

if __name__ == "__main__":
    db = load_index()
    retriever = db.as_retriever(search_kwargs={"k": 5})
    chain = build_chain(db)

    print("\nDoomsday AI ready. Type 'exit' to quit.\n")

    while True:
        query = input("You: ")
        if query.lower() == "exit":
            break

        search_query = expand_query(query, llm)

        docs = retriever.invoke(search_query)
        sources = []
        for doc in docs:
            title = doc.metadata.get("title", "Unknown")
            source = doc.metadata.get("source", "Unknown")
            entry = f"{title} ({source})"
            if entry not in sources:
                sources.append(entry)

        response = chain.invoke(search_query)
        print(f"\nDoomsday AI: {response}\n")
        print(f"\nSources: {', '.join(sources[:3])}\n")