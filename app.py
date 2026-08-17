import streamlit as st
import requests


# ==========================================
# Page Config
# ==========================================

st.set_page_config(
    page_title="Atomcamp AI Assistant",
    page_icon="🤖",
    layout="wide"
)

API_URL = "https://atomcamp-ai-assistant.runsite.app"


# ==========================================
# Custom CSS
# ==========================================

st.markdown(
    """
    <style>

    .login-title {
        text-align: center;
        font-size: 30px;
        font-weight: 700;
        margin-bottom: 5px;
    }

    .login-subtitle {
        text-align: center;
        color: #666666;
        margin-bottom: 30px;
    }

    .login-footer {
        text-align: center;
        color: #888888;
        font-size: 13px;
        margin-top: 25px;
    }

    #MainMenu {
        visibility: hidden;
    }

    footer {
        visibility: hidden;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ==========================================
# Session State
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "access_token" not in st.session_state:
    st.session_state.access_token = None

if "username" not in st.session_state:
    st.session_state.username = None

if "role" not in st.session_state:
    st.session_state.role = None

# NEW: Login/Register mode
if "auth_mode" not in st.session_state:
    st.session_state.auth_mode = "login"


# ==========================================
# LOGIN / REGISTER PAGE
# ==========================================

if st.session_state.access_token is None:

    left, center, right = st.columns([1, 2, 1])

    with center:

        st.markdown(
            '<div style="text-align:center;font-size:55px;">🤖</div>',
            unsafe_allow_html=True
        )

        # ======================================
        # LOGIN PAGE
        # ======================================

        if st.session_state.auth_mode == "login":

            st.markdown(
                '<div class="login-title">'
                'Atomcamp AI Assistant'
                '</div>',
                unsafe_allow_html=True
            )

            st.markdown(
                '<div class="login-subtitle">'
                'Welcome back! Please login to continue.'
                '</div>',
                unsafe_allow_html=True
            )

            # Username

            username = st.text_input(
                "Username",
                placeholder="Enter your username",
                key="login_username"
            )

            # Password

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password",
                key="login_password"
            )

            st.write("")

            # Login Button

            if st.button(
                "Login",
                use_container_width=True,
                type="primary"
            ):

                if not username.strip():

                    st.error(
                        "Please enter your username."
                    )

                elif not password:

                    st.error(
                        "Please enter your password."
                    )

                else:

                    try:

                        response = requests.post(
                            f"{API_URL}/login",
                            data={
                                "username": username.strip(),
                                "password": password
                            },
                            timeout=30
                        )

                        if response.status_code == 200:

                            result = response.json()

                            st.session_state.access_token = (
                                result["access_token"]
                            )

                            st.session_state.username = (
                                username.strip()
                            )

                            st.session_state.role = (
                                result.get("role", "user")
                            )

                            st.session_state.messages = []

                            st.success(
                                "Login successful!"
                            )

                            st.rerun()

                        elif response.status_code == 401:

                            st.error(
                                "Invalid username or password."
                            )

                        else:

                            st.error(
                                f"Login failed: {response.text}"
                            )

                    except requests.exceptions.ConnectionError:

                        st.error(
                            "Unable to connect to the server. "
                            "Please make sure FastAPI is running."
                        )

                    except requests.exceptions.Timeout:

                        st.error(
                            "The server took too long to respond. "
                            "Please try again."
                        )

                    except requests.exceptions.RequestException as e:

                        st.error(
                            f"Something went wrong: {str(e)}"
                        )

            st.write("")

            st.markdown(
                "<div style='text-align:center;'>"
                "Don't have an account?"
                "</div>",
                unsafe_allow_html=True
            )

            st.write("")

            # Go to Register

            if st.button(
                "Create an Account",
                use_container_width=True
            ):

                st.session_state.auth_mode = "register"

                st.rerun()

        # ======================================
        # REGISTER PAGE
        # ======================================

        else:

            st.markdown(
                '<div class="login-title">'
                'Create Account'
                '</div>',
                unsafe_allow_html=True
            )

            st.markdown(
                '<div class="login-subtitle">'
                'Create your account to use Atomcamp AI Assistant.'
                '</div>',
                unsafe_allow_html=True
            )

            # Username

            register_username = st.text_input(
                "Username",
                placeholder="Choose a username",
                key="register_username"
            )

            # Password

            register_password = st.text_input(
                "Password",
                type="password",
                placeholder="Create a password",
                key="register_password"
            )

            # Confirm Password

            confirm_password = st.text_input(
                "Confirm Password",
                type="password",
                placeholder="Confirm your password",
                key="confirm_password"
            )

            st.write("")

            # Register Button

            if st.button(
                "Register",
                use_container_width=True,
                type="primary"
            ):

                if not register_username.strip():

                    st.error(
                        "Please enter a username."
                    )

                elif not register_password:

                    st.error(
                        "Please enter a password."
                    )

                elif register_password != confirm_password:

                    st.error(
                        "Passwords do not match."
                    )

                else:

                    try:

                        response = requests.post(
                            f"{API_URL}/register",
                            data={
                                "username": register_username.strip(),
                                "password": register_password
                            },
                            timeout=30
                        )

                        if response.status_code == 200:

                            st.success(
                                "Account created successfully!"
                            )

                            st.info(
                                "You can now login with your new account."
                            )

                            # Go back to login

                            st.session_state.auth_mode = "login"

                            # Clear registration fields

                            st.success("Registration successful!")
                            st.rerun()

                        elif response.status_code == 400:

                            result = response.json()

                            st.error(
                                result.get(
                                    "detail",
                                    "Username already exists."
                                )
                            )

                        else:

                            st.error(
                                f"Registration failed: "
                                f"{response.text}"
                            )

                    except requests.exceptions.ConnectionError:

                        st.error(
                            "Unable to connect to the server. "
                            "Please make sure FastAPI is running."
                        )

                    except requests.exceptions.Timeout:

                        st.error(
                            "The server took too long to respond."
                        )

                    except requests.exceptions.RequestException as e:

                        st.error(
                            f"Something went wrong: {str(e)}"
                        )

            st.write("")

            st.markdown(
                "<div style='text-align:center;'>"
                "Already have an account?"
                "</div>",
                unsafe_allow_html=True
            )

            st.write("")

            # Back to Login

            if st.button(
                "Back to Login",
                use_container_width=True
            ):

                st.session_state.auth_mode = "login"

                st.rerun()

        # ======================================
        # Footer
        # ======================================

        st.markdown(
            '<div class="login-footer">'
            'Atomcamp AI Assistant'
            '<br>'
            'Secure Login'
            '</div>',
            unsafe_allow_html=True
        )

    st.stop()


# ==========================================
# Authentication Header
# ==========================================

AUTH_HEADERS = {
    "Authorization": (
        f"Bearer {st.session_state.access_token}"
    )
}


# ==========================================
# Main Application
# ==========================================

st.title("Atomcamp AI Assistant")

st.caption(
    "Chat with PDFs and Websites using "
    "FastAPI + LangChain + FAISS + Gemini"
)


# ==========================================
# Sidebar
# ==========================================

with st.sidebar:

    # ======================================
    # Account
    # ======================================

    st.header("👤 Account")

    st.write(
        f"**Username:** "
        f"{st.session_state.username}"
    )

    st.write(
        f"**Role:** "
        f"{st.session_state.role}"
    )

    st.divider()

    # ======================================
    # Logout
    # ======================================

    if st.button(
        "🚪 Logout",
        use_container_width=True
    ):

        st.session_state.access_token = None
        st.session_state.username = None
        st.session_state.role = None
        st.session_state.messages = []

        # Return to Login page

        st.session_state.auth_mode = "login"

        st.rerun()

    # ======================================
    # ADMIN ONLY
    # Knowledge Base
    # ======================================

    if st.session_state.role == "admin":

        st.divider()

        st.header("📚 Knowledge Base")

        uploaded_files = st.file_uploader(
            "Upload PDF Files",
            type=["pdf"],
            accept_multiple_files=True
        )

        website_url = st.text_input(
            "Website URL",
            placeholder="https://www.atomcamp.com"
        )

        if uploaded_files:

            st.subheader("Uploaded PDFs")

            for pdf in uploaded_files:

                st.write(
                    f"📄 {pdf.name}"
                )

        st.divider()

        # ==================================
        # Create Knowledge Base
        # ==================================

        if st.button(
            "Create Knowledge Base",
            use_container_width=True
        ):

            if (
                not uploaded_files
                and website_url.strip() == ""
            ):

                st.warning(
                    "Please upload at least one PDF "
                    "or enter a Website URL."
                )

            else:

                files = []

                if uploaded_files:

                    for pdf in uploaded_files:

                        files.append(
                            (
                                "files",
                                (
                                    pdf.name,
                                    pdf.getvalue(),
                                    "application/pdf"
                                )
                            )
                        )

                with st.spinner(
                    "Creating Knowledge Base..."
                ):

                    try:

                        response = requests.post(
                            f"{API_URL}/upload",
                            files=files,
                            data={
                                "website_url": website_url
                            },
                            headers=AUTH_HEADERS,
                            timeout=600
                        )

                    except requests.exceptions.ConnectionError:

                        st.error(
                            "FastAPI server is not running."
                        )

                        st.stop()

                    except requests.exceptions.Timeout:

                        st.error(
                            "The server took too long to respond."
                        )

                        st.stop()

                    except requests.exceptions.RequestException as e:

                        st.error(
                            f"Request failed: {str(e)}"
                        )

                        st.stop()

                if response.status_code == 200:

                     result = response.json()

                     if result.get("status") == "processing":

                            st.success(
                                  "Files uploaded successfully!"
                            )

                            st.info(
                               "Knowledge Base creation has started "
                               "in the background. Please wait for "
                              "processing to complete."
                                  )

                     else:

                                   st.success(
                                        "Knowledge Base Created Successfully!"
                                     )

                elif response.status_code == 401:

                    st.error(
                        "Your session has expired. "
                        "Please login again."
                    )

                    st.session_state.access_token = None
                    st.session_state.username = None
                    st.session_state.role = None

                    st.session_state.auth_mode = "login"

                    st.rerun()

                elif response.status_code == 403:

                    st.error(
                        "Admin access required."
                    )

                else:

                    st.error(
                        response.text
                    )

    # ======================================
    # Clear Chat
    # ======================================

    st.divider()

    if st.button(
        "🗑 Clear Chat",
        use_container_width=True
    ):

        st.session_state.messages = []

        st.rerun()


# ==========================================
# CHAT SECTION
# Available to BOTH User and Admin
# ==========================================

st.subheader("💬 Chat")


# ==========================================
# Previous Messages
# ==========================================

for message in st.session_state.messages:

    with st.chat_message(
        message["role"]
    ):

        st.write(
            message["content"]
        )


# ==========================================
# Chat Input
# ==========================================

question = st.chat_input(
    "Ask your question..."
)


if question:

    # ======================================
    # User Message
    # ======================================

    with st.chat_message("user"):

        st.write(question)

    st.session_state.messages.append(
        {
            "role": "user",
            "content": question
        }
    )

    # ======================================
    # Ask API
    # ======================================

    with st.spinner("Thinking..."):

        try:

            response = requests.post(
                f"{API_URL}/chat",

                json={
                    "question": question
                },

                headers=AUTH_HEADERS,

                timeout=120
            )

        except requests.exceptions.ConnectionError:

            st.error(
                "FastAPI server is not running."
            )

            st.stop()

        except requests.exceptions.Timeout:

            st.error(
                "The server took too long to respond."
            )

            st.stop()

        except requests.exceptions.RequestException as e:

            st.error(
                f"Request failed: {str(e)}"
            )

            st.stop()

    # ======================================
    # Response
    # ======================================

    if response.status_code == 200:

        result = response.json()

        answer = result["answer"]

        with st.chat_message("assistant"):

            st.write(answer)

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": answer
            }
        )

        # ==================================
        # Sources
        # ==================================

        if result.get("sources"):

            with st.expander(
                "📚 Sources Used"
            ):

                for source in result["sources"]:

                    if source["file"].startswith(
                        "http"
                    ):

                        st.write(
                            f"🌐 {source['file']}"
                        )

                    else:

                        st.write(
                            f"📄 {source['file']} "
                            f"| Page {source['page']}"
                        )

    elif response.status_code == 401:

        st.error(
            "Your session has expired. "
            "Please login again."
        )

        st.session_state.access_token = None
        st.session_state.username = None
        st.session_state.role = None
        st.session_state.messages = []

        st.session_state.auth_mode = "login"

        st.rerun()

    else:

        st.error(
            response.text
        )


# ==========================================
# Footer
# ==========================================

st.divider()

st.caption(
    "Built with Streamlit + FastAPI + "
    "LangChain + FAISS + Gemini"
)