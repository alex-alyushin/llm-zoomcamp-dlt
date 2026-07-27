from typing import Any

import dlt
from dlt.sources.rest_api import RESTAPIConfig, rest_api_resources

PAGE_SIZE = 1000  # API max per request
MAX_ROWS = 20_000  # cap total rows pulled, via paginator.maximum_offset


@dlt.source(name="agent_traces")
def agent_traces_source() -> Any:
    """Load data from the Claude Code Agent Logs API (test/fake data service).

    No authentication required.
    """
    config: RESTAPIConfig = {
        "client": {
            "base_url": "https://test-agent-traces-api-xt2e7ottma-ew.a.run.app/",
            "paginator": {
                "type": "offset",
                "limit": PAGE_SIZE,
                "offset": 0,
                "limit_param": "limit",
                "offset_param": "offset",
                "total_path": "total",
                "maximum_offset": MAX_ROWS,
            },
        },
        "resources": [
            {
                "name": "logs",
                "endpoint": {
                    "path": "logs",
                    "data_selector": "logs",
                },
                "primary_key": "index",
            },
        ],
    }
    yield from rest_api_resources(config)


def load_logs() -> None:
    pipeline = dlt.pipeline(
        pipeline_name="agent_traces_pipeline",
        destination="duckdb",
        dataset_name="agent_traces",
        dev_mode=True,
    )

    load_info = pipeline.run(agent_traces_source(), write_disposition="replace")
    print(load_info)


if __name__ == "__main__":
    load_logs()
