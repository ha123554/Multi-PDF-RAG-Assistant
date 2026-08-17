import time
import requests
from bs4 import BeautifulSoup

from langchain_core.documents import Document


def load_website(url):

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0 Safari/537.36"
        ),
        "Accept": (
            "text/html,application/xhtml+xml,"
            "application/xml;q=0.9,image/avif,image/webp,"
            "*/*;q=0.8"
        ),
        "Accept-Language": "en-US,en;q=0.9",
        "Connection": "keep-alive",
    }

    # ==========================================
    # Try Request Multiple Times
    # ==========================================

    max_retries = 3

    for attempt in range(max_retries):

        try:

            response = requests.get(
                url,
                headers=headers,
                timeout=(15, 60),
                stream=True
            )

            response.raise_for_status()

            # ==================================
            # Read Response Safely
            # ==================================

            content = response.content

            response.close()

            # ==================================
            # Parse HTML
            # ==================================

            soup = BeautifulSoup(
                content,
                "html.parser"
            )

            # ==================================
            # Remove Unnecessary Parts
            # ==================================

            for tag in soup(
                ["script", "style", "nav", "footer",
                 "header", "noscript"]
            ):
                tag.decompose()

            # ==================================
            # Extract Text
            # ==================================

            text = soup.get_text(
                separator=" "
            )

            text = " ".join(
                text.split()
            )

            # ==================================
            # Check Empty Page
            # ==================================

            if not text.strip():

                print(
                    f"No readable content found: {url}"
                )

                return []

            # ==================================
            # Create LangChain Document
            # ==================================

            document = Document(
                page_content=text,
                metadata={
                    "source": url
                }
            )

            print(
                f"Successfully loaded: {url}"
            )

            return [document]

        except requests.exceptions.RequestException as e:

            print(
                f"Attempt {attempt + 1}/{max_retries} "
                f"failed for {url}: {e}"
            )

            if attempt < max_retries - 1:

                time.sleep(2)

            else:

                print(
                    f"Giving up on: {url}"
                )

                return []

        except Exception as e:

            print(
                f"Unexpected error while loading "
                f"{url}: {type(e).__name__}: {e}"
            )

            return []

    return []