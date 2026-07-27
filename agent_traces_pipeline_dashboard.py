import marimo

__generated_with = "0.23.13"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import altair as alt
    import dlt

    return alt, dlt, mo


@app.cell
def _(dlt):
    pipeline = dlt.attach("agent_traces_pipeline")
    dataset = pipeline.dataset()
    return (dataset,)


@app.cell
def _(mo):
    mo.md("""
    # Agent Traces Usage Report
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
            date_trunc('hour', timestamp) AS hour,
            count(*) AS events
        FROM logs
        GROUP BY 1
        ORDER BY 1
    """).df()
    return (df_chart1,)


@app.cell
def _(alt, df_chart1):
    _chart = alt.Chart(df_chart1).mark_line(point=True).encode(
        x=alt.X("hour:T", title="Hour"),
        y=alt.Y("events:Q", title="Events"),
        tooltip=["hour:T", "events:Q"]
    ).properties(title="Activity Trend Over Time")
    _chart
    return


@app.cell
def _(dataset):
    df_chart6 = dataset("""
        SELECT
            session_id,
            count(*) AS messages
        FROM logs
        GROUP BY 1
    """).df()
    return (df_chart6,)


@app.cell
def _(alt, df_chart6):
    _chart = alt.Chart(df_chart6).mark_bar().encode(
        x=alt.X("messages:Q", bin=alt.Bin(maxbins=15), title="Messages per session"),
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
            name AS tool_name,
            count(*) AS calls
        FROM logs__message__content
        WHERE type = 'tool_use'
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
            message__model AS model,
            count(*) AS messages
        FROM logs
        WHERE message__model IS NOT NULL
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
def _(dataset):
    df_chart8 = dataset("""
        SELECT
            message__stop_reason AS stop_reason,
            count(*) AS messages
        FROM logs
        WHERE message__stop_reason IS NOT NULL
        GROUP BY 1
        ORDER BY messages DESC
    """).df()
    return (df_chart8,)


@app.cell
def _(alt, df_chart8):
    _chart = alt.Chart(df_chart8).mark_bar().encode(
        x=alt.X("stop_reason:N", sort="-y", title="Stop reason"),
        y=alt.Y("messages:Q", title="Assistant messages"),
        tooltip=["stop_reason:N", "messages:Q"]
    ).properties(title="Stop Reason Breakdown")
    _chart
    return


@app.cell
def _(mo):
    mo.md("""
    ## Tokens, Projects and Branches
    """)
    return


@app.cell
def _(dataset):
    df_chart3 = dataset("""
        WITH hourly AS (
            SELECT
                date_trunc('hour', timestamp) AS hour,
                usage__input_tokens,
                usage__output_tokens
            FROM logs
            WHERE type = 'assistant'
        )
        SELECT hour, 'input' AS token_type, sum(usage__input_tokens) AS tokens FROM hourly GROUP BY 1
        UNION ALL
        SELECT hour, 'output' AS token_type, sum(usage__output_tokens) AS tokens FROM hourly GROUP BY 1
        ORDER BY hour
    """).df()
    return (df_chart3,)


@app.cell
def _(alt, df_chart3):
    _chart = alt.Chart(df_chart3).mark_bar().encode(
        x=alt.X("hour:T", title="Hour"),
        y=alt.Y("tokens:Q", title="Tokens"),
        color=alt.Color("token_type:N", title="Token type"),
        tooltip=["hour:T", "token_type:N", "tokens:Q"]
    ).properties(title="Token Usage Over Time")
    _chart
    return


@app.cell
def _(dataset):
    df_chart5 = dataset("""
        SELECT
            cwd,
            count(*) AS events
        FROM logs
        WHERE cwd IS NOT NULL
        GROUP BY 1
        ORDER BY events DESC
    """).df()
    return (df_chart5,)


@app.cell
def _(alt, df_chart5):
    _chart = alt.Chart(df_chart5).mark_bar().encode(
        x=alt.X("events:Q", title="Events"),
        y=alt.Y("cwd:N", sort="-x", title="Project"),
        tooltip=["cwd:N", "events:Q"]
    ).properties(title="Activity by Project")
    _chart
    return


@app.cell
def _(dataset):
    df_chart7 = dataset("""
        SELECT
            git_branch,
            count(*) AS events
        FROM logs
        WHERE git_branch IS NOT NULL
        GROUP BY 1
        ORDER BY events DESC
    """).df()
    return (df_chart7,)


@app.cell
def _(alt, df_chart7):
    _chart = alt.Chart(df_chart7).mark_bar().encode(
        x=alt.X("git_branch:N", sort="-y", title="Branch"),
        y=alt.Y("events:Q", title="Events"),
        tooltip=["git_branch:N", "events:Q"]
    ).properties(title="Activity by Git Branch")
    _chart
    return


if __name__ == "__main__":
    app.run()
