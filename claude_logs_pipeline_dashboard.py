import marimo

__generated_with = "0.23.13"
app = marimo.App(width="medium")


app._unparsable_cell(
    r"""
    rimport marimo as mo
    import altair as alt
    import dlt
    """,
    name="_"
)


@app.cell
def _(dlt):
    pipeline = dlt.attach("claude_logs_pipeline")
    dataset = pipeline.dataset()
    return (dataset,)


@app.cell
def _(mo):
    mo.md("""
    # Claude Code Usage Report
    """)
    return


@app.cell
def _(mo):
    mo.md("""
    ## Activity Over Time
    """)
    return


@app.cell
def _(dataset):
    df_chart1 = dataset("""
        SELECT
            date_trunc('day', timestamp) AS day,
            count(*) AS events
        FROM logs
        WHERE timestamp IS NOT NULL
        GROUP BY 1
        ORDER BY 1
    """).df()
    return (df_chart1,)


@app.cell
def _(alt, df_chart1):
    _chart = alt.Chart(df_chart1).mark_line(point=True).encode(
        x=alt.X("day:T", title="Day"),
        y=alt.Y("events:Q", title="Events"),
        tooltip=["day:T", "events:Q"]
    ).properties(title="Daily Activity Trend")
    _chart
    return


@app.cell
def _(dataset):
    df_chart5 = dataset("""
        SELECT
            date_trunc('day', timestamp) AS day,
            count(DISTINCT session_id) AS sessions
        FROM logs
        WHERE timestamp IS NOT NULL
        GROUP BY 1
        ORDER BY 1
    """).df()
    return (df_chart5,)


@app.cell
def _(alt, df_chart5):
    _chart = alt.Chart(df_chart5).mark_bar().encode(
        x=alt.X("day:T", title="Day"),
        y=alt.Y("sessions:Q", title="Sessions"),
        tooltip=["day:T", "sessions:Q"]
    ).properties(title="Sessions Per Day")
    _chart
    return


@app.cell
def _(dataset):
    df_chart7 = dataset("""
        SELECT
            extract(hour FROM timestamp) AS hour,
            count(*) AS events
        FROM logs
        WHERE timestamp IS NOT NULL
        GROUP BY 1
        ORDER BY 1
    """).df()
    return (df_chart7,)


@app.cell
def _(alt, df_chart7):
    _chart = alt.Chart(df_chart7).mark_bar().encode(
        x=alt.X("hour:O", title="Hour of day (UTC)"),
        y=alt.Y("events:Q", title="Events"),
        tooltip=["hour:O", "events:Q"]
    ).properties(title="Activity by Hour of Day (UTC)")
    _chart
    return


@app.cell
def _(dataset):
    df_chart6 = dataset("""
        SELECT
            session_id,
            count(*) AS messages
        FROM logs
        WHERE type IN ('user', 'assistant')
        GROUP BY 1
    """).df()
    return (df_chart6,)


@app.cell
def _(alt, df_chart6):
    _chart = alt.Chart(df_chart6).mark_bar().encode(
        x=alt.X("messages:Q", bin=alt.Bin(maxbins=30), title="Messages per session"),
        y=alt.Y("count():Q", title="Number of sessions"),
        tooltip=[alt.Tooltip("count():Q", title="Sessions")]
    ).properties(title="Messages per Session (Distribution)")
    _chart
    return


@app.cell
def _(mo):
    mo.md("""
    ## Tools and Models
    """)
    return


@app.cell
def _(dataset):
    df_chart2 = dataset("""
        SELECT
            json_extract_string(c.value, '$.name') AS tool_name,
            count(*) AS calls
        FROM logs, json_each(json_extract(message, '$.content')) AS c
        WHERE type = 'assistant'
          AND json_extract_string(c.value, '$.type') = 'tool_use'
        GROUP BY 1
        ORDER BY calls DESC
    """).df()
    return (df_chart2,)


@app.cell
def _(alt, df_chart2):
    _chart = alt.Chart(df_chart2).mark_bar().encode(
        x=alt.X("calls:Q", title="Calls"),
        y=alt.Y("tool_name:N", sort="-x", title="Tool"),
        tooltip=["tool_name:N", "calls:Q"]
    ).properties(title="Tool Usage Breakdown")
    _chart
    return


@app.cell
def _(dataset):
    df_chart4 = dataset("""
        SELECT
            json_extract_string(message, '$.model') AS model,
            count(*) AS messages
        FROM logs
        WHERE type = 'assistant' AND json_extract_string(message, '$.model') IS NOT NULL
        GROUP BY 1
        ORDER BY messages DESC
    """).df()
    return (df_chart4,)


@app.cell
def _(alt, df_chart4):
    _chart = alt.Chart(df_chart4).mark_bar().encode(
        x=alt.X("model:N", sort="-y", title="Model"),
        y=alt.Y("messages:Q", title="Assistant messages"),
        tooltip=["model:N", "messages:Q"]
    ).properties(title="Model Usage Split")
    _chart
    return


@app.cell
def _(mo):
    mo.md("""
    ## Tokens and Cache Efficiency
    """)
    return


@app.cell
def _(dataset):
    df_chart3 = dataset("""
        WITH daily AS (
            SELECT
                date_trunc('day', timestamp) AS day,
                CAST(json_extract(message, '$.usage.input_tokens') AS BIGINT) AS input_tokens,
                CAST(json_extract(message, '$.usage.output_tokens') AS BIGINT) AS output_tokens,
                CAST(json_extract(message, '$.usage.cache_read_input_tokens') AS BIGINT) AS cache_read_tokens,
                CAST(json_extract(message, '$.usage.cache_creation_input_tokens') AS BIGINT) AS cache_creation_tokens
            FROM logs
            WHERE type = 'assistant' AND timestamp IS NOT NULL
        )
        SELECT day, 'input' AS token_type, sum(input_tokens) AS tokens FROM daily GROUP BY 1
        UNION ALL
        SELECT day, 'output' AS token_type, sum(output_tokens) AS tokens FROM daily GROUP BY 1
        UNION ALL
        SELECT day, 'cache_read' AS token_type, sum(cache_read_tokens) AS tokens FROM daily GROUP BY 1
        UNION ALL
        SELECT day, 'cache_creation' AS token_type, sum(cache_creation_tokens) AS tokens FROM daily GROUP BY 1
        ORDER BY day
    """).df()
    return (df_chart3,)


@app.cell
def _(alt, df_chart3):
    _chart = alt.Chart(df_chart3).mark_bar().encode(
        x=alt.X("day:T", title="Day"),
        y=alt.Y("tokens:Q", title="Tokens"),
        color=alt.Color("token_type:N", title="Token type"),
        tooltip=["day:T", "token_type:N", "tokens:Q"]
    ).properties(title="Token Usage Over Time")
    _chart
    return


@app.cell
def _(dataset):
    df_chart8 = dataset("""
        WITH daily AS (
            SELECT
                date_trunc('day', timestamp) AS day,
                CAST(json_extract(message, '$.usage.input_tokens') AS BIGINT) AS input_tokens,
                CAST(json_extract(message, '$.usage.cache_read_input_tokens') AS BIGINT) AS cache_read_tokens,
                CAST(json_extract(message, '$.usage.cache_creation_input_tokens') AS BIGINT) AS cache_creation_tokens
            FROM logs
            WHERE type = 'assistant' AND timestamp IS NOT NULL
        )
        SELECT
            day,
            100.0 * sum(cache_read_tokens)
                / NULLIF(sum(input_tokens) + sum(cache_read_tokens) + sum(cache_creation_tokens), 0)
                AS cache_hit_pct
        FROM daily
        GROUP BY 1
        ORDER BY 1
    """).df()
    return (df_chart8,)


@app.cell
def _(alt, df_chart8):
    _chart = alt.Chart(df_chart8).mark_line(point=True).encode(
        x=alt.X("day:T", title="Day"),
        y=alt.Y("cache_hit_pct:Q", title="Cache read % of total input tokens"),
        tooltip=["day:T", alt.Tooltip("cache_hit_pct:Q", format=".1f")]
    ).properties(title="Cache Hit Efficiency Over Time")
    _chart
    return


if __name__ == "__main__":
    app.run()
