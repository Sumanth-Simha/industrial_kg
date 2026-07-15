from __future__ import annotations

import time

from graph_db.connection import Neo4jConnection
from graph_db.loaders.generic_loader import GenericNodeLoader
from graph_db.loaders.relationship_loader import RelationshipLoader


def main():
    overall_start = time.perf_counter()

    node_loader = GenericNodeLoader()

    try:

        node_loader.load_all()

    finally:

        node_loader.close()

    relationship_loader = RelationshipLoader()

    try:

        relationship_loader.load()

    finally:

        relationship_loader.close()

    overall_elapsed = time.perf_counter() - overall_start

    count_conn = Neo4jConnection()
    try:
        with count_conn.driver.session() as session:
            total_nodes = session.run("MATCH (n) RETURN count(n) AS count").single()["count"]
            total_relationships = session.run("MATCH ()-[r]->() RETURN count(r) AS count").single()["count"]
    finally:
        count_conn.close()

    overall_rows = total_nodes + total_relationships
    overall_rate = overall_rows / overall_elapsed if overall_elapsed > 0 else 0.0

    print("\nIndustrial Knowledge Graph Load Summary")
    print("=" * 70)
    print(f"Total nodes: {total_nodes:,}")
    print(f"Total relationships: {total_relationships:,}")
    print(f"Overall throughput: {overall_rate:,.1f} rows/sec")
    print(f"Overall execution time: {overall_elapsed:.2f} sec")
    print("-" * 70)
    print("Time per entity:")
    for entity, stats in node_loader.summary.items():
        print(
            f"  {entity:<22} {int(stats['rows']):,} rows | {float(stats['rows_per_sec']):,.1f} rows/sec | {float(stats['elapsed']):.2f} sec"
        )
    print("-" * 70)
    print("Time per relationship type:")
    for relationship_type, stats in relationship_loader.summary.items():
        print(
            f"  {relationship_type:<22} {int(stats['rows']):,} rows | {float(stats['rows_per_sec']):,.1f} rows/sec | {float(stats['elapsed']):.2f} sec"
        )
    print("=" * 70)


if __name__ == "__main__":
    main()