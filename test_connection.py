from etl.neo4j_connection import Neo4jConnection

db = Neo4jConnection()

db.execute("""
CREATE (:Test {name:'Industrial KG'})
""")

db.close()

print("Connected Successfully!")