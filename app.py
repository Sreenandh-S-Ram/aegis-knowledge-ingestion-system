
import streamlit as st

from src.answering import answer_question, EVALUATION_QUESTIONS
from src.database import get_connection

st.set_page_config(
    page_title="Aegis Knowledge System",
    page_icon="⚙️",
    layout="wide"
)

st.title("Aegis Knowledge Ingestion System")
st.caption(
    "Ask questions about the Aegis Series-7 Hydraulic Control System."
)

question = st.text_input(
    "Ask a question",
    placeholder="What must be true before starting the Hydraulic Power Unit?"
)

if st.button("Search", type="primary"):

    if not question.strip():
        st.warning("Please enter a question.")

    else:
        with st.spinner("Checking the ingested Aegis documents..."):

            result = answer_question(question)

        st.subheader("1. Exact Answer")
        st.write(result["answer"])

        st.subheader("2. Supporting Claims")

        if result.get("claims"):
            for claim in result["claims"]:
                st.markdown(f"- {claim}")
        else:
            st.write(
                "No supporting claims can be confirmed "
                "from the supplied documents."
            )

        st.subheader("3. Evidence")

        if result.get("evidence"):

            for i, item in enumerate(result["evidence"], 1):

                st.markdown(
                    f"**{i}. {item.get('filename', 'Unknown source')}**"
                )

                st.write(
                    f"Page/slide: {item.get('page') or 'Not recorded'}"
                )

                if item.get("section"):
                    st.write(f"Section: {item['section']}")

                st.write(item.get("excerpt", ""))

                st.caption(
                    f"Fact ID: {item.get('fact_id')} | "
                    f"Match score: {item.get('score')}"
                )

                st.divider()

        else:
            st.warning(
                "No matching source passage was found. "
                "Rebuild the database and try again."
            )


st.divider()

if st.button("Evaluate 23 questions"):
    st.session_state["run_evaluation"] = True

if st.session_state.get("run_evaluation"):

    st.subheader("Evaluation — 23 Questions")

    for i, q in enumerate(EVALUATION_QUESTIONS, 1):

        with st.expander(f"Q{i}. {q}"):

            result = answer_question(q)

            st.markdown("**1. Exact Answer**")
            st.write(result["answer"])

            st.markdown("**2. Supporting Claims**")

            if result["claims"]:
                for claim in result["claims"]:
                    st.markdown(f"- {claim}")
            else:
                st.write("No verified claim available.")

            st.markdown("**3. Evidence**")

            for item in result["evidence"]:

                st.write(
                    f"{item.get('filename')} — "
                    f"Page {item.get('page') or 'N/A'}"
                )

                st.caption(item.get("excerpt", ""))


with st.sidebar:

    st.header("System Status")

    try:
        with get_connection() as con:

            documents = con.execute(
                "SELECT COUNT(*) FROM documents"
            ).fetchone()[0]

            chunks = con.execute(
                "SELECT COUNT(*) FROM facts"
            ).fetchone()[0]

        st.metric("Ingested documents", documents)
        st.metric("Searchable chunks", chunks)

    except Exception as exc:
        st.error(f"Database not ready: {exc}")

    st.caption(
        "After replacing ingest.py, run: "
        "python ingest.py --rebuild"
    )
