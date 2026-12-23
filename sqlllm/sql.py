
import os
import re
import sqlite3

from dotenv import load_dotenv
from google import genai

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "student.db")

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


# 1.
def get_database_schema(db_path):

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        AND name NOT LIKE 'sqlite_%'
        ORDER BY name
    """)

    tables = cursor.fetchall()

    schema = {}

    for (table_name,) in tables:

        # Get column information
        cursor.execute(
            f'PRAGMA table_info("{table_name}")'
        )

        columns = cursor.fetchall()

        column_details = []

        for column in columns:

            column_details.append({
                "name": column[1],
                "type": column[2],
                "primary_key": bool(column[5])
            })

        # Get foreign key relationships
        cursor.execute(
            f'PRAGMA foreign_key_list("{table_name}")'
        )

        foreign_keys = cursor.fetchall()

        relationships = []

        for fk in foreign_keys:

            relationships.append({
                "column": fk[3],
                "references_table": fk[2],
                "references_column": fk[4]
            })

        schema[table_name] = {
            "columns": column_details,
            "relationships": relationships
        }

    conn.close()

    return schema


# 2. Build dynamic prompt
def create_sql_prompt(schema):

    schema_description = ""

    for table_name, details in schema.items():

        schema_description += f"\nTable: {table_name}\n"

        schema_description += "Columns:\n"

        for column in details["columns"]:

            schema_description += (
                f"- {column['name']} "
                f"({column['type']})"
            )

            if column["primary_key"]:
                schema_description += " PRIMARY KEY"

            schema_description += "\n"

        if details["relationships"]:

            schema_description += "Relationships:\n"

            for relationship in details["relationships"]:

                schema_description += (
                    f"- {table_name}."
                    f"{relationship['column']} references "
                    f"{relationship['references_table']}."
                    f"{relationship['references_column']}\n"
                )

    prompt = f"""
You are an expert Text-to-SQL engineer.

Your task is to convert natural language questions
into valid SQLite SQL queries.

DATABASE SCHEMA:

{schema_description}

RULES:

1. Use only tables and columns available in the schema.
2. Use JOIN when information from multiple tables is required.
3. Use the correct foreign key relationships for JOIN operations.
4. Generate valid SQLite SQL syntax.
5. Return only one SQL query.
6. Only generate SELECT queries.
7. Never generate INSERT, UPDATE, DELETE, DROP,
   ALTER, CREATE or other modification statements.
8. Do not include Markdown code blocks.
9. Do not include explanations.
10. Do not invent tables or columns.
11. Always return a valid SQL query, even when
    the user asks for database information.

12. If the user asks for all tables, columns,
    or database structure, generate an appropriate
    SELECT query using SQLite metadata tables.

13. Never return explanations or conversational
    responses.

Return only the SQL query.
"""

    return prompt


# 3. Generate SQL using Gemini
def get_gemini_response(question, prompt):

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=f"""
    {prompt}

    USER QUESTION:
    {question}
    """
        )

    return response.text.strip()


# 4. Validate generated SQL
def validate_sql(sql):

    sql = sql.strip()

    # Remove optional SQL markdown fences
    sql = re.sub(
        r"^```(?:sql)?\s*|\s*```$",
        "",
        sql,
        flags=re.IGNORECASE
    ).strip()

    # Only SELECT or WITH queries are allowed
    if not re.match(
        r"^(SELECT|WITH)\b",
        sql,
        flags=re.IGNORECASE
    ):
        raise ValueError("Only SELECT queries are allowed.")

    # Reject multiple statements
    if ";" in sql.rstrip(";"):
        raise ValueError("Multiple SQL statements are not allowed.")

    # Reject modification statements
    forbidden = re.compile(
        r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|"
        r"REPLACE|ATTACH|DETACH|PRAGMA|VACUUM)\b",
        re.IGNORECASE
    )

    if forbidden.search(sql):
        raise ValueError("Unsafe SQL operation detected.")

    return sql


# 5. Execute SQL in read-only mode
def read_sql_query(sql, db_path):

    sql = validate_sql(sql)

    # Open database in read-only mode
    database_uri = f"file:{db_path}?mode=ro"

    conn = sqlite3.connect(
        database_uri,
        uri=True
    )

    try:

        conn.execute("PRAGMA query_only = ON")

        cursor = conn.cursor()

        cursor.execute(sql)

        rows = cursor.fetchall()

        columns = [
            description[0]
            for description in cursor.description
        ]

        return columns, rows

    finally:

        conn.close()
