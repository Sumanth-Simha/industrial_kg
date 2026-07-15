from neo4j import GraphDatabase
from config.settings import *

class Neo4jConnection:

    def __init__(self):

        self.driver = GraphDatabase.driver(
            NEO4J_URI,
            auth=(NEO4J_USER, NEO4J_PASSWORD)
        )

    def close(self):
        self.driver.close()

    def execute(self, query, parameters=None):

        with self.driver.session() as session:
            session.run(query, parameters or {})