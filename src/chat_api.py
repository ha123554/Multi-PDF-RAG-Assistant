from src.embeddings import load_vector_store
from src.chatbot import get_llm


def ask_question(question):

    try:

        # ==========================================
        # Load Vector Database
        # ==========================================

        vector_store = load_vector_store()

        # ==========================================
        # Find Relevant Documents
        # ==========================================

        docs = vector_store.similarity_search(
            question,
            k=3
        )

        # ==========================================
        # Create Context
        # ==========================================

        context = "\n\n".join(
            doc.page_content
            for doc in docs
        )

        # ==========================================
        # Get Gemini LLM
        # ==========================================

        llm = get_llm()

        # ==========================================
        # Ask Question
        # ==========================================

        response = llm.invoke(
            f"""
You are an AI Assistant.

Answer ONLY using the given context.

If the answer is not available in the context, say:
"I couldn't find this information in the provided documents."

Do not mention the context.
Do not add unnecessary information.

Context:
{context}

Question:
{question}
"""
        )

        # ==========================================
        # Extract Clean Text Response
        # ==========================================

        content = response.content

        if isinstance(content, str):

            answer = content

        elif isinstance(content, list):

            text_parts = []

            for item in content:

                if isinstance(item, str):

                    text_parts.append(item)

                elif isinstance(item, dict):

                    text = item.get("text")

                    if text:
                        text_parts.append(text)

            answer = "\n".join(text_parts)

        else:

            answer = str(content)

        # ==========================================
        # Sources
        # ==========================================

        sources = []

        for doc in docs:

            source = doc.metadata.get(
                "source",
                "Unknown"
            )

            page = doc.metadata.get(
                "page",
                0
            )

            sources.append(
                {
                    "file": source,
                    "page": page + 1
                }
            )

        # ==========================================
        # Return Clean Response
        # ==========================================

        return {
            "answer": answer,
            "sources": sources
        }

    except Exception as e:

        print(
            f"ERROR while answering question: "
            f"{type(e).__name__}: {e}"
        )

        raise e