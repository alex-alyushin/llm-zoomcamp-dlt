"""dlt filesystem pipeline: load raw Claude log JSONL files into DuckDB."""

import dlt
from dlt.sources.filesystem import filesystem, read_jsonl


def load_logs() -> None:
    """Load this project's Claude session log files into DuckDB.

    bucket_url is read from .dlt/config.toml under [sources.filesystem].
    file_glob is set inline so it lives next to the code that depends on it.
    """
    pipeline = dlt.pipeline(
        pipeline_name="claude_logs_pipeline",
        destination="duckdb",
        dataset_name="claude_logs",
        dev_mode=True,  # fresh dataset on every run during dev
    )

    reader = (filesystem(file_glob="*.jsonl") | read_jsonl()).with_name("logs")
    # keep nested dicts/lists as JSON instead of unpacking into child tables/columns —
    # dict keys here include free-text (e.g. question text), which would otherwise
    # mint a new column per distinct key and grow the schema unbounded
    reader.max_table_nesting = 0

    load_info = pipeline.run(reader, write_disposition="replace")
    print(load_info)
    print(pipeline.last_trace.last_normalize_info)


if __name__ == "__main__":
    load_logs()
