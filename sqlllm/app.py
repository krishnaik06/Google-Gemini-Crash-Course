
import streamlit as st

from sql import (
    DB_PATH,
    get_database_schema,
    create_sql_prompt,
    get_gemini_response,
    read_sql_query
)

st.set_page_config(
    page_title="Multi-Table Text-to-SQL",
    page_icon="🗄️",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# Custom styling
st.markdown("""
<style>
    .block-container {
        max-width: 1400px;
        padding-top: 2rem;
        padding-bottom: 3rem;
        padding-left: 3rem;
        padding-right: 3rem;
    }

    h1 {
        font-size: 2.2rem;
        font-weight: 650;
    }

    .subtitle {
        color: #888888;
        font-size: 1rem;
        margin-bottom: 2rem;
    }

    div.stButton > button {
        border-radius: 8px;
        min-height: 42px;
        font-weight: 600;
    }

    div[data-testid="stCode"] {
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)


# Application Header
st.title("🗄️ Multi-Table Text-to-SQL")

st.markdown(
    '<p class="subtitle">'
    'Ask questions about your database using natural language. '
    'Generate SQL queries and retrieve results automatically.'
    '</p>',
    unsafe_allow_html=True
)



# Database Schema Extraction


try:

    schema = get_database_schema(DB_PATH)

    if not schema:
        st.error("No tables found in the database.")
        st.stop()

    # Build dynamic prompt internally
    prompt = create_sql_prompt(schema)

except Exception as e:

    st.error(f"Database connection error: {e}")
    st.stop()



# User Input


with st.container(border=True):

    st.subheader("Ask Your Database")

    with st.form("sql_query_form"):

        question = st.text_area(
            "Enter your question",
            placeholder=(
                "Example: Show all students enrolled "
                "in Data Science."
            ),
            height=100
        )

        submit = st.form_submit_button(
            "Generate SQL & Execute",
            type="primary",
            width="stretch"
        )



# Generate SQL and Retrieve Results


if submit:

    if not question.strip():

        st.warning("Please enter a question.")

    else:

        try:

            # Generate SQL
            with st.spinner("Generating SQL query..."):

                response =get_gemini_response(
                    question,
                    prompt
                )

            st.subheader("Generated SQL")

            st.code(
                response,
                language="sql"
            )

            # Execute SQL
            with st.spinner("Executing database query..."):

                columns, rows = read_sql_query(
                    response,
                    DB_PATH
                )

            st.subheader("Query Results")

            if rows:

                results = [
                    dict(zip(columns, row))
                    for row in rows
                ]

                st.dataframe(
                    results,
                    width="stretch",
                    height=420,
                    hide_index=True
                )

                st.success(
                    f"Successfully retrieved {len(rows)} records."
                )

            else:

                st.info("No records found.")

        except Exception as e:

            st.error(f"Error: {e}")


# Footer
st.divider()

st.caption(
    "Multi-Table Text-to-SQL | Powered by Gemini, "
    "SQLite and Streamlit"
)
