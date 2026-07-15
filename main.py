from graph_rag import GraphRAGPipeline


def main():

    pipeline = GraphRAGPipeline()

    print("=" * 80)
    print("Industrial Knowledge Graph Assistant")
    print("Type 'exit' to quit.")
    print("=" * 80)

    while True:

        question = input("\nQuestion > ").strip()

        if question.lower() in {"exit", "quit"}:
            break

        if not question:
            continue

        try:
            response = pipeline.answer(question)

            print("\nAnswer")
            print("-" * 80)
            print(response["answer"])

        except Exception as e:
            print("\nError:", e)

    pipeline.close()


if __name__ == "__main__":
    main()