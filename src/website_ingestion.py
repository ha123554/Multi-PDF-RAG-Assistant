from src.website_crawler import get_public_links
from src.web_loader import load_website


def load_website_data(base_url):

    print(f"Starting website ingestion: {base_url}")

    # ==========================================
    # Get Public Links
    # ==========================================

    try:

        pages = get_public_links(
            base_url,
            limit=10
        )

    except Exception as e:

        print(
            f"Failed to crawl website {base_url}: {e}"
        )

        return []

    print(
        f"Found {len(pages)} pages."
    )

    # ==========================================
    # Load Website Pages
    # ==========================================

    all_documents = []

    for page in pages:

        try:

            documents = load_website(page)

            if documents:

                all_documents.extend(
                    documents
                )

                print(
                    f"Loaded: {page}"
                )

            else:

                print(
                    f"No content found: {page}"
                )

        except Exception as e:

            print(
                f"Failed: {page} | {type(e).__name__}: {e}"
            )

            continue

    # ==========================================
    # Final Result
    # ==========================================

    print(
        f"Total website documents: "
        f"{len(all_documents)}"
    )

    return all_documents