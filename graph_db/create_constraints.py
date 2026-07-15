from pathlib import Path
from graph_db.connection import Neo4jConnection
def execute_schema():
    """
    Executes every Cypher statement inside schema.cypher.
    """

    schema_file = Path(__file__).parent / "cypher" / "schema.cypher"

    if not schema_file.exists():
        raise FileNotFoundError(f"{schema_file} not found.")

    cypher = schema_file.read_text(encoding="utf-8")

    statements = [
        stmt.strip()
        for stmt in cypher.split(";")
        if stmt.strip()
    ]

    conn = Neo4jConnection()

    try:
        with conn.driver.session() as session:

            for statement in statements:
                session.run(statement)
                print("Executed:")
                print(statement)
                print("-" * 60)

        print("\n✅ All constraints created successfully!")

    finally:
        conn.close()


if __name__ == "__main__":
    execute_schema()