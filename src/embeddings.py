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

    # Smaller batches reduce request pressure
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

        try:

            batch_store = FAISS.from_documents(
                batch,
                embeddings
            )

            if vector_store is None:

                vector_store = batch_store

            else:

                vector_store.merge_from(
                    batch_store
                )

        except Exception as e:

            error_message = str(e)

            print(
                f"❌ Error while embedding batch "
                f"{start}-{end}: {error_message}"
            )

            # Gemini quota error
            if (
                "RESOURCE_EXHAUSTED" in error_message
                or "429" in error_message
                or "quota" in error_message.lower()
            ):

                raise RuntimeError(
                    "Gemini embedding quota has been exceeded. "
                    "Please wait for the quota to reset or "
                    "use a Gemini API plan with available "
                    "embedding quota."
                ) from e

            raise

        # Wait between batches
        if end < len(chunks):

            print(
                "Waiting 35 seconds before next batch..."
            )

            time.sleep(35)

    print(
        "✅ All embeddings created!"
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
        "✅ Vector Database Saved!"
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
        "✅ Vector Database Loaded!"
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