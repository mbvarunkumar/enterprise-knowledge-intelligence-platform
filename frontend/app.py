
import requests
import gradio as gr


API_URL = "http://127.0.0.1:8000"


def get_headers(token):

    return {
        "Authorization": f"Bearer {token}"
    }


def get_error(response):

    try:
        return str(
            response.json().get(
                "detail",
                "Request failed."
            )
        )

    except ValueError:
        return "Request failed."


def login_user(user_id, password):

    try:

        response = requests.post(
            f"{API_URL}/auth/login",
            json={
                "user_id": user_id,
                "password": password
            },
            timeout=30
        )

        if response.status_code != 200:
            raise gr.Error(get_error(response))

        token = response.json()["access_token"]

        profile_response = requests.get(
            f"{API_URL}/auth/me",
            headers=get_headers(token),
            timeout=30
        )

        if profile_response.status_code != 200:
            raise gr.Error(
                get_error(profile_response)
            )

        profile = profile_response.json()

        departments = profile[
            "allowed_departments"
        ]

        welcome = (
            f"### Welcome, {profile['name']}\n"
            f"**Department:** {profile['department']}\n\n"
            f"**Authorized departments:** "
            f"{', '.join(departments)}"
        )

        return (
            token,
            None,
            gr.update(visible=False),
            gr.update(visible=True),
            welcome,
            gr.update(
                choices=["All authorized departments"]
                + departments,
                value="All authorized departments"
            ),
            [],
            "",
            "",
            ""
        )

    except requests.RequestException:
        raise gr.Error(
            "Unable to connect to the backend."
        )


def chat_user(
    question,
    history,
    token,
    session_id,
    department
):

    if not token:
        raise gr.Error("Please log in first.")

    if not question.strip():
        raise gr.Error("Please enter a question.")

    selected_department = (
        None
        if department == "All authorized departments"
        else department
    )

    try:

        response = requests.post(
            f"{API_URL}/chat",
            headers=get_headers(token),
            json={
                "question": question,
                "session_id": session_id,
                "department": selected_department,
                "top_k": 5
            },
            timeout=120
        )

        if response.status_code == 401:
            raise gr.Error(
                "Session expired. Please log in again."
            )

        if response.status_code != 200:
            raise gr.Error(get_error(response))

        result = response.json()

        answer = result["answer"]

        history = list(history or [])

        history.append({
            "role": "user",
            "content": question
        })

        history.append({
            "role": "assistant",
            "content": answer
        })

        sources = "### Sources\n\n"

        if result["sources"]:

            for source in result["sources"]:

                sources += (
                    f"- **[{source['source_id']}]** "
                    f"{source['filename']}\n"
                    f"  - Department: "
                    f"{source['department']}\n"
                )

                if source.get("page") is not None:
                    sources += (
                        f"  - Page: {source['page']}\n"
                    )

        else:
            sources += "No sources retrieved."

        metrics = (
            f"### Response metrics\n\n"
            f"- Status: {result['status']}\n"
            f"- Latency: "
            f"{result['latency_seconds']:.2f} seconds\n"
            f"- Retrieved chunks: "
            f"{result['retrieved_chunks']}\n"
            f"- Generation tokens: "
            f"{result['token_usage']['total_tokens']}\n"
            f"- Query rewritten: "
            f"{result['query_rewritten']}\n"
            f"- Model: {result['model'] or 'Not invoked'}"
        )

        return (
            "",
            history,
            result["session_id"],
            sources,
            metrics
        )

    except requests.RequestException:
        raise gr.Error(
            "Backend connection failed or timed out."
        )


def new_chat():

    return [], None, "", "", ""


def logout():

    return (
        "",
        None,
        [],
        "",
        "",
        "",
        gr.update(visible=True),
        gr.update(visible=False),
        "",
        ""
    )


with gr.Blocks(
    title="TechNova Knowledge Intelligence"
) as demo:

    token_state = gr.State("")
    session_state = gr.State(None)

    gr.Markdown(
        "# TechNova Enterprise Knowledge Intelligence Platform"
    )

    gr.Markdown(
        "Secure AI-powered enterprise knowledge assistant"
    )

    with gr.Column(visible=True) as login_panel:

        gr.Markdown("## Employee Login")

        user_id = gr.Textbox(
            label="Employee ID",
            placeholder="employee_001"
        )

        password = gr.Textbox(
            label="Password",
            type="password"
        )

        login_button = gr.Button(
            "Login",
            variant="primary"
        )

    with gr.Column(visible=False) as chat_panel:

        profile = gr.Markdown()

        with gr.Row():

            department = gr.Dropdown(
                label="Department",
                choices=[],
                interactive=True
            )

            new_chat_button = gr.Button(
                "New Conversation"
            )

            logout_button = gr.Button("Logout")

        with gr.Row():

            with gr.Column(scale=3):

                chatbot = gr.Chatbot(
                    label="TechNova Assistant",
                    height=450
                )

                question = gr.Textbox(
                    label="Ask a question",
                    placeholder=(
                        "Ask about enterprise policies..."
                    )
                )

                send_button = gr.Button(
                    "Send",
                    variant="primary"
                )

            with gr.Column(scale=1):

                sources = gr.Markdown()

                metrics = gr.Markdown()

    login_button.click(
        fn=login_user,
        inputs=[user_id, password],
        outputs=[
            token_state,
            session_state,
            login_panel,
            chat_panel,
            profile,
            department,
            chatbot,
            sources,
            metrics,
            password
        ]
    )

    chat_inputs = [
        question,
        chatbot,
        token_state,
        session_state,
        department
    ]

    chat_outputs = [
        question,
        chatbot,
        session_state,
        sources,
        metrics
    ]

    send_button.click(
        fn=chat_user,
        inputs=chat_inputs,
        outputs=chat_outputs
    )

    question.submit(
        fn=chat_user,
        inputs=chat_inputs,
        outputs=chat_outputs
    )

    new_chat_button.click(
        fn=new_chat,
        outputs=[
            chatbot,
            session_state,
            sources,
            metrics,
            question
        ]
    )

    department.change(
        fn=new_chat,
        outputs=[
            chatbot,
            session_state,
            sources,
            metrics,
            question
        ]
    )

    logout_button.click(
        fn=logout,
        outputs=[
            token_state,
            session_state,
            chatbot,
            sources,
            metrics,
            question,
            login_panel,
            chat_panel,
            user_id,
            password
        ]
    )


if __name__ == "__main__":

    demo.launch(
        server_name="127.0.0.1",
        server_port=7860,
        share=False
    )
