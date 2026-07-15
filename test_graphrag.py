from graph_rag import GraphRAGPipeline

pipeline = GraphRAGPipeline()

response = pipeline.answer(
    "Which machine has the highest number of faults?"
)

print("=" * 80)
print("QUESTION:")
print(response["question"])

print("\nGENERATED CYPHER:")
print(response["generated_cypher"])

print("\nGRAPH RESULTS:")
print(response["graph_results"])

print("\nANSWER:")
print(response["answer"])

print("\nEXECUTION TIME:")
print(response["execution_time"])