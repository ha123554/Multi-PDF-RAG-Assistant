import os
import time

from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS


# ==========================================
# Vector Database Path
# ==========================================

VECTOR_DB_PATH = "vector_db"


# ==========================================
# Gemini Embeddings
# ==========================================

def get_embeddings():
    return GoogleGenerativeAIEmbeddings(
        model="models/gemini-embedding-001"
    )


# ==========================================
# Create Vector Store
# ==========================================

def create_vector_store(chunks):

    if not chunks:
        raise ValueError(
            "No documents/chunks were found to create embeddings."
        )

    embeddings = get_embeddings()

    print(
        f"Creating embeddings for {len(chunks)} chunks..."
    )

    # Keep batches reasonably small
    batch_size = 10

    vector_store = None

    for i in range(0, len(chunks), batch_size):

        batch = chunks[i:i + batch_size]

        start = i + 1

        end = min(
            i + batch_size,
            len(chunks)
        )

        print(
            f"Embedding chunks "
            f"{start} to {end} "
            f"of {len(chunks)}"
        )

        max_retries = 3

        for attempt in range(max_retries):

            try:

                batch_store = FAISS.from_documents(
                    batch,
                    embeddings
                )

                break

            except Exception as e:

                error_message = str(e)

                print(
                    f"Embedding error "
                    f"(attempt {attempt + 1}/{max_retries}): "
                    f"{error_message}"
                )

                # Gemini quota / rate limit
                if (
                    "RESOURCE_EXHAUSTED" in error_message
                    or "429" in error_message
                    or "quota" in error_message.lower()
                    or "rate" in error_message.lower()
                ):

                    if attempt < max_retries - 1:

                        wait_time = 30 * (attempt + 1)

                        print(
                            f"Waiting {wait_time} seconds "
                            f"before retry..."
                        )

                        time.sleep(wait_time)

                        continue

                raise

        # ----------------------------------
        # Merge batch into vector store
        # ----------------------------------

        if vector_store is None:

            vector_store = batch_store

        else:

            vector_store.merge_from(
                batch_store
            )

    print(
        "All embeddings created successfully!"
    )

    return vector_store


# ==========================================
# Save Vector Store
# ==========================================

def save_vector_store(vector_store):

    if vector_store is None:

        raise ValueError(
            "Cannot save an empty vector store."
        )

    os.makedirs(
        VECTOR_DB_PATH,
        exist_ok=True
    )

    vector_store.save_local(
        VECTOR_DB_PATH
    )

    print(
        "Vector Database Saved!"
    )


# ==========================================
# Load Vector Store
# ==========================================

def load_vector_store():

    embeddings = get_embeddings()

    vector_store = FAISS.load_local(
        VECTOR_DB_PATH,
        embeddings,
        allow_dangerous_deserialization=True
    )

    print(
        "Vector Database Loaded!"
    )

    return vector_store


# ==========================================
# Check Vector DB
# ==========================================

def vector_store_exists():

    faiss_file = os.path.join(
        VECTOR_DB_PATH,
        "index.faiss"
    )

    pkl_file = os.path.join(
        VECTOR_DB_PATH,
        "index.pkl"
    )

    return (
        os.path.exists(faiss_file)
        and os.path.exists(pkl_file)
    )