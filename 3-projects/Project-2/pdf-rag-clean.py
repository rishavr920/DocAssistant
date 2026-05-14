import os
import logging
from langchain_community.document_loaders import UnstructuredPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

# Configure logging
logging.basicConfig(level=logging.INFO)

# Constants
DOC_PATH = "./data/BOI.pdf"
MODEL_NAME = "phi3"
EMBEDDING_MODEL = "nomic-embed-text"
VECTOR_STORE_PATH = "./chroma_db"


def ingest_pdf(doc_path):
    """Load PDF documents."""
    if os.path.exists(doc_path):
        loader = UnstructuredPDFLoader(file_path=doc_path)
        data = loader.load()
        logging.info("✅ PDF loaded successfully.")
        return data
    else:
        logging.error(f"❌ PDF file not found at path: {doc_path}")
        return None


def split_documents(documents):
    """Split documents into smaller chunks."""
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1200,
        chunk_overlap=300
    )
    chunks = text_splitter.split_documents(documents)
    logging.info(f"✅ Documents split into {len(chunks)} chunks.")
    return chunks


def create_vector_db(chunks):
    """Create or load a vector database."""
    
    embedding = OllamaEmbeddings(model=EMBEDDING_MODEL)

    # If DB already exists → load it
    if os.path.exists(VECTOR_STORE_PATH):
        vector_db = Chroma(
            persist_directory=VECTOR_STORE_PATH,
            embedding_function=embedding
        )
        logging.info("✅ Loaded existing vector DB.")
    else:
        vector_db = Chroma.from_documents(
            documents=chunks,
            embedding=embedding,
            persist_directory=VECTOR_STORE_PATH
        )
        vector_db.persist()
        logging.info("✅ Created and saved new vector DB.")

    return vector_db


def create_retriever(vector_db):
    """Create a simple retriever."""
    retriever = vector_db.as_retriever(search_kwargs={"k": 3})
    logging.info("✅ Retriever created.")
    return retriever


def create_chain(retriever):
    """Create the RAG chain."""

    llm = ChatOllama(model=MODEL_NAME)

    template = """Answer the question based ONLY on the following context:
{context}

Question: {question}
"""

    prompt = ChatPromptTemplate.from_template(template)

    chain = (
        {"context": retriever, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )

    logging.info("✅ RAG chain created.")
    return chain


def main():
    # Step 1: Load PDF
    data = ingest_pdf(DOC_PATH)
    if data is None:
        return

    # Step 2: Split
    chunks = split_documents(data)

    # Step 3: Vector DB
    vector_db = create_vector_db(chunks)

    # Step 4: Retriever
    retriever = create_retriever(vector_db)

    # Step 5: Chain
    chain = create_chain(retriever)

    # Step 6: Query loop (interactive 🔥)
    print("\n💬 Ask questions (type 'exit' to quit)\n")

    while True:
        question = input("👉 Question: ")

        if question.lower() == "exit":
            break

        try:
            response = chain.invoke(question)
            print("\n🤖 Answer:")
            print(response)
            print("\n" + "-"*50 + "\n")

        except Exception as e:
            print(f"❌ Error: {e}")


if __name__ == "__main__":
    main()