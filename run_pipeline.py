from etl import build_processed_data, export_graph_data


if __name__ == "__main__":
    outputs = build_processed_data()
    export_graph_data(outputs)
