import json
import os
import requests
import streamlit as st

st.set_page_config(
    page_title="Prompt A/B Platform",
    page_icon="🧪",
    layout="wide"
)

st.title("Prompt Versioning & A/B Testing Platform")
st.caption("Dashboard connected to the FastAPI backend")

API = st.sidebar.text_input(
    "API URL",
    os.getenv("API_URL", "http://127.0.0.1:8000")
).rstrip("/")


def api_request(method, path, payload=None, params=None):
    try:
        response = requests.request(
            method,
            API + path,
            json=payload,
            params=params,
            timeout=180
        )

        if not response.ok:
            st.error(
                f"API Error {response.status_code}: {response.text}"
            )
            return None

        try:
            return response.json()
        except ValueError:
            return response.text

    except requests.RequestException as error:
        st.error(f"Cannot connect to API: {error}")
        return None


def show_result(result):
    if result is not None:
        st.json(result)


# API status
if st.sidebar.button("Check API connection"):
    show_result(api_request("GET", "/"))

overview, templates_tab, experiments_tab, production_tab = st.tabs([
    "Overview",
    "Templates & Versions",
    "A/B Experiments",
    "Production"
])


# ==========================================
# OVERVIEW
# ==========================================

with overview:
    st.subheader("Platform Overview")

    if st.button("Refresh Templates"):
        st.session_state["templates"] = api_request("GET", "/templates/")

    templates = st.session_state.get("templates")

    if templates is None:
        templates = api_request("GET", "/templates/")
        st.session_state["templates"] = templates

    if isinstance(templates, list):
        col1, col2 = st.columns(2)
        col1.metric("Prompt Templates", len(templates))

        total_versions = sum(
            len(item.get("versions", []))
            for item in templates
            if isinstance(item, dict)
        )
        col2.metric("Prompt Versions", total_versions)

        st.subheader("Available Templates")
        st.dataframe(templates, use_container_width=True)
    else:
        st.info("Templates are not available. Check the API connection.")


# ==========================================
# TEMPLATES AND VERSIONS
# ==========================================

with templates_tab:
    st.subheader("Create a Prompt Template")

    with st.form("create_template_form"):
        name = st.text_input("Template name")
        description = st.text_area("Description")
        prompt = st.text_area(
            "Initial prompt",
            height=150,
            placeholder="Example: Hello {customer_name}"
        )
        author = st.text_input("Author")
        commit = st.text_input("Commit message")

        create_template = st.form_submit_button("Create Template")

    if create_template:
        result = api_request(
            "POST",
            "/templates/",
            {
                "name": name,
                "description": description,
                "initial_prompt_text": prompt,
                "author": author,
                "commit_message": commit
            }
        )
        show_result(result)
        st.session_state.pop("templates", None)

    st.divider()
    st.subheader("Manage Existing Templates")

    templates = api_request("GET", "/templates/")

    if isinstance(templates, list) and templates:
        template_options = {
            f'{item["id"]} - {item["name"]}': item["id"]
            for item in templates
        }

        selected_template = st.selectbox(
            "Select Template",
            list(template_options.keys())
        )
        template_id = template_options[selected_template]

        versions = api_request(
            "GET",
            f"/templates/{template_id}/versions/"
        )

        st.write("Versions")
        show_result(versions)

        st.markdown("#### Create New Version")

        with st.form("create_version_form"):
            new_prompt = st.text_area("Prompt text", height=130)
            version_author = st.text_input("Version author")
            version_commit = st.text_input("Commit message")
            save_version = st.form_submit_button("Save New Version")

        if save_version:
            result = api_request(
                "POST",
                f"/templates/{template_id}/versions/",
                {
                    "prompt_text": new_prompt,
                    "author": version_author,
                    "commit_message": version_commit
                }
            )
            show_result(result)

        st.markdown("#### Compare Two Versions")

        col_a, col_b = st.columns(2)
        version_a = col_a.number_input(
            "Version A", min_value=1, step=1, key="diff_a"
        )
        version_b = col_b.number_input(
            "Version B", min_value=1, step=1, value=2, key="diff_b"
        )

        if st.button("Compare Versions"):
            result = api_request(
                "GET",
                f"/templates/{template_id}/diff",
                params={"v1": int(version_a), "v2": int(version_b)}
            )
            show_result(result)

        st.markdown("#### Promote a Version")

        promote_version = st.number_input(
            "Version number to promote",
            min_value=1,
            step=1,
            key="promote_version"
        )

        if st.button("Promote to Production"):
            result = api_request(
                "POST",
                f"/templates/{template_id}/versions/{int(promote_version)}/promote"
            )
            show_result(result)

    else:
        st.info("Create a template first.")


# ==========================================
# A/B EXPERIMENTS
# ==========================================

with experiments_tab:
    st.subheader("Create Experiment")

    with st.form("create_experiment_form"):
        experiment_name = st.text_input("Experiment name")
        experiment_description = st.text_area("Description")
        create_experiment = st.form_submit_button("Create Experiment")

    if create_experiment:
        result = api_request(
            "POST",
            "/experiments/",
            {
                "name": experiment_name,
                "description": experiment_description
            }
        )
        show_result(result)

    st.divider()
    st.subheader("Manage an Experiment")

    experiment_id = st.number_input(
        "Experiment ID",
        min_value=1,
        step=1
    )

    with st.expander("Add Experiment Variant"):
        with st.form("variant_form"):
            version_id = st.number_input(
                "Prompt Version ID", min_value=1, step=1
            )
            variant_key = st.selectbox("Variant", ["A", "B"])
            traffic = st.number_input(
                "Traffic percentage",
                min_value=0.0,
                max_value=100.0,
                value=50.0
            )
            add_variant = st.form_submit_button("Add Variant")

        if add_variant:
            result = api_request(
                "POST",
                f"/experiments/{int(experiment_id)}/variants/",
                {
                    "prompt_version_id": int(version_id),
                    "variant_key": variant_key,
                    "traffic_percentage": traffic
                }
            )
            show_result(result)

    with st.expander("Execute Experiment"):
        with st.form("execute_form"):
            variables_text = st.text_area(
                "Variables (JSON)",
                '{"customer_name": "Sara", "message": "My order is late."}'
            )
            execute = st.form_submit_button("Run A/B Test")

        if execute:
            try:
                variables = json.loads(variables_text)
                result = api_request(
                    "POST",
                    f"/experiments/{int(experiment_id)}/execute",
                    {"variables": variables}
                )
                show_result(result)
            except json.JSONDecodeError:
                st.error("Invalid JSON. Please check your variables.")

    st.divider()
    st.subheader("Experiment Results")

    if st.button("Load Results"):
        result = api_request(
            "GET",
            f"/experiments/{int(experiment_id)}/results"
        )
        show_result(result)

    if st.button("Load Metrics"):
        result = api_request(
            "GET",
            f"/experiments/{int(experiment_id)}/metrics"
        )
        show_result(result)

    if st.button("Run Statistical Analysis"):
        result = api_request(
            "GET",
            f"/experiments/{int(experiment_id)}/statistics"
        )
        show_result(result)

    st.divider()
    st.subheader("Blind Human Evaluation")

    if st.button("Load Blind Evaluation"):
        result = api_request(
            "GET",
            f"/experiments/{int(experiment_id)}/blind-evaluation"
        )
        show_result(result)

    with st.form("human_evaluation_form"):
        result_id = st.number_input(
            "Result ID",
            min_value=1,
            step=1
        )
        evaluator_id = st.text_input(
            "Evaluator ID",
            value="reviewer_01"
        )
        score = st.slider("Score", 1, 5, 4)
        feedback = st.text_area("Feedback")
        submit_evaluation = st.form_submit_button("Submit Evaluation")

    if submit_evaluation:
        result = api_request(
            "POST",
            f"/evaluations/{int(result_id)}",
            {
                "evaluator_id": evaluator_id,
                "score": score,
                "feedback": feedback
            }
        )
        show_result(result)


# ==========================================
# PRODUCTION
# ==========================================

with production_tab:
    st.subheader("Generate Using Production Version")

    with st.form("production_form"):
        production_template_id = st.number_input(
            "Template ID", min_value=1, step=1
        )
        version_number = st.number_input(
            "Version number (required by API)",
            min_value=1,
            value=1,
            step=1
        )
        production_variables = st.text_area(
            "Variables (JSON)",
            '{"customer_name": "Sara", "message": "My order is late."}'
        )
        generate = st.form_submit_button("Generate")

    if generate:
        try:
            variables = json.loads(production_variables)

            result = api_request(
                "POST",
                "/generate/production",
                {
                    "template_id": int(production_template_id),
                    "version_number": int(version_number),
                    "variables": variables
                }
            )
            show_result(result)

        except json.JSONDecodeError:
            st.error("Invalid JSON. Please check your variables.")
