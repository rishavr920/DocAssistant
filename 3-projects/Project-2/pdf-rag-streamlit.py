import streamlit as st
import os
import shutil
import logging

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

logging.basicConfig(level=logging.INFO)

MODEL_NAME = "phi3"
EMBEDDING_MODEL = "nomic-embed-text"

PERSIST_DIRECTORY = "./chroma_db"
UPLOAD_DIR = "./uploaded_pdfs"

os.makedirs(UPLOAD_DIR, exist_ok=True)


# PDF LOADING
def ingest_pdf(pdf_path):

    loader = PyPDFLoader(file_path=pdf_path)

    data = loader.load()

    logging.info("PDF loaded successfully")

    return data


# SPLITTING
def split_documents(documents):

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1200,
        chunk_overlap=300
    )

    chunks = text_splitter.split_documents(documents)

    logging.info(f"Split into {len(chunks)} chunks")

    return chunks


# VECTOR DATABASE
def load_vector_db(pdf_path):

    embedding = OllamaEmbeddings(model=EMBEDDING_MODEL)

    # Remove old DB
    if os.path.exists(PERSIST_DIRECTORY):
        shutil.rmtree(PERSIST_DIRECTORY)

    logging.info("Creating new vector database...")

    data = ingest_pdf(pdf_path)

    chunks = split_documents(data)

    vector_db = Chroma.from_documents(
        documents=chunks,
        embedding=embedding,
        persist_directory=PERSIST_DIRECTORY
    )

    vector_db.persist()

    logging.info("Vector DB created successfully")

    return vector_db


# RAG CHAIN 
def create_chain(vector_db):

    retriever = vector_db.as_retriever(
        search_kwargs={"k": 3}
    )

    llm = ChatOllama(model=MODEL_NAME)

    template = """
Answer the question based ONLY on the following context:

{context}

Question: {question}
"""

    prompt = ChatPromptTemplate.from_template(template)

    chain = (
        {
            "context": retriever,
            "question": RunnablePassthrough()
        }
        | prompt
        | llm
        | StrOutputParser()
    )

    return chain


# STREAMLIT UI 
def main():

    st.set_page_config(
        page_title="RAG PDF Assistant",
        layout="centered"
    )

    st.title("📄 RAG PDF Assistant")
    st.write("Upload any PDF and ask unlimited questions from it.")

    # SESSION STATE
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    #PDF UPLOAD 
    uploaded_file = st.file_uploader(
        "Upload your PDF",
        type=["pdf"]
    )

    if uploaded_file is not None:

        # Save uploaded PDF
        pdf_path = os.path.join(
            UPLOAD_DIR,
            uploaded_file.name
        )

        with open(pdf_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        st.success(f"✅ Uploaded: {uploaded_file.name}")

        # Process only once
        if (
            "current_pdf" not in st.session_state
            or st.session_state.current_pdf != uploaded_file.name
        ):

            with st.spinner("Processing PDF... 📚"):

                vector_db = load_vector_db(pdf_path)

                st.session_state.vector_db = vector_db
                st.session_state.current_pdf = uploaded_file.name

        # SHOW OLD CHATS 
        for chat in st.session_state.chat_history:

            with st.chat_message("user"):
                st.write(chat["question"])

            with st.chat_message("assistant"):
                st.write(chat["answer"])

        # QUESTION INPUT 
        user_input = st.chat_input(
            "Ask another question from your PDF..."
        )

        # ANSWER
        if user_input:

            # Show user question instantly
            with st.chat_message("user"):
                st.write(user_input)

            with st.spinner("Thinking... 🤔"):

                try:

                    chain = create_chain(
                        st.session_state.vector_db
                    )

                    response = chain.invoke(user_input)

                    # Show assistant response
                    with st.chat_message("assistant"):
                        st.write(response)

                    # Save chat history
                    st.session_state.chat_history.append({
                        "question": user_input,
                        "answer": response
                    })

                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")

    else:
        st.info("👆 Upload a PDF to begin")


# RUN APP 
if __name__ == "__main__":
    main()
