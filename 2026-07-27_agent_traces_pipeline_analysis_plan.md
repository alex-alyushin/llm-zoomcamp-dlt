# Analysis Plan: agent_traces_pipeline

## Connection
pipeline: agent_traces_pipeline
dataset: agent_traces_20260727084832
destination: duckdb

## Profile Summary
| table | rows | key columns | notes |
|-------|------|-------------|-------|
| logs | 20,000 | type, session_id, timestamp, message__model, usage__input_tokens, usage__output_tokens, cwd, git_branch | Synthetic test data from the Claude Code Agent Logs API. 2,476 sessions, timeline spans only ~1.6 days (2026-01-01 to 2026-01-02), so hour-of-day is flat/uniform — used full hourly timeline instead of daily grain. No cache token fields (unlike real Claude Code logs). |
| logs__message__content | 19,668 | type, name (tool name), text | Child table from message.content blocks (text/tool_use); `name` holds the tool name for tool_use blocks. |

## Questions
1. [x] How does activity change over the timeline? → Chart 1
2. [x] Which tools does the agent call most? → Chart 2
3. [x] How are tokens spent over time? → Chart 3
4. [x] Which model versions are used? → Chart 4
5. [x] Which projects (cwd) see the most activity? → Chart 5
6. [x] How long do sessions typically run (in messages)? → Chart 6
7. [x] Which git branches see the most activity? → Chart 7
8. [x] How often do turns end in a tool call vs a final answer? → Chart 8

## Data Gaps
(none)

## Chart 1: Activity Trend Over Time
question: How does activity change over the timeline?
type: line
x: timestamp (hour)
y: count(*)
source: logs

```sql
SELECT
    date_trunc('hour', timestamp) AS hour,
    count(*) AS events
FROM logs
GROUP BY 1
ORDER BY 1
```

```altair
alt.Chart(df).mark_line(point=True).encode(
    x=alt.X("hour:T", title="Hour"),
    y=alt.Y("events:Q", title="Events"),
    tooltip=["hour:T", "events:Q"]
).properties(title="Activity Trend Over Time")
```

## Chart 2: Tool Usage Breakdown
question: Which tools does the agent call most?
type: bar
x: count(*)
y: tool_name
source: logs__message__content

```sql
SELECT
    name AS tool_name,
    count(*) AS calls
FROM logs__message__content
WHERE type = 'tool_use'
GROUP BY 1
ORDER BY calls DESC
```

```altair
alt.Chart(df).mark_bar().encode(
    x=alt.X("calls:Q", title="Calls"),
    y=alt.Y("tool_name:N", sort="-x", title="Tool"),
    tooltip=["tool_name:N", "calls:Q"]
).properties(title="Tool Usage Breakdown")
```

## Chart 3: Token Usage Over Time
question: How are tokens spent over time?
type: stacked bar
x: timestamp (hour)
y: sum(tokens) by token_type
source: logs

```sql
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
```

```altair
alt.Chart(df).mark_bar().encode(
    x=alt.X("hour:T", title="Hour"),
    y=alt.Y("tokens:Q", title="Tokens"),
    color=alt.Color("token_type:N", title="Token type"),
    tooltip=["hour:T", "token_type:N", "tokens:Q"]
).properties(title="Token Usage Over Time")
```

## Chart 4: Model Usage Split
question: Which model versions are used?
type: bar
x: model
y: count(*)
source: logs

```sql
SELECT
    message__model AS model,
    count(*) AS messages
FROM logs
WHERE message__model IS NOT NULL
GROUP BY 1
ORDER BY messages DESC
```

```altair
alt.Chart(df).mark_bar().encode(
    x=alt.X("model:N", sort="-y", title="Model"),
    y=alt.Y("messages:Q", title="Assistant messages"),
    tooltip=["model:N", "messages:Q"]
).properties(title="Model Usage Split")
```

## Chart 5: Activity by Project
question: Which projects (cwd) see the most activity?
type: bar
x: cwd
y: count(*)
source: logs

```sql
SELECT
    cwd,
    count(*) AS events
FROM logs
WHERE cwd IS NOT NULL
GROUP BY 1
ORDER BY events DESC
```

```altair
alt.Chart(df).mark_bar().encode(
    x=alt.X("events:Q", title="Events"),
    y=alt.Y("cwd:N", sort="-x", title="Project"),
    tooltip=["cwd:N", "events:Q"]
).properties(title="Activity by Project")
```

## Chart 6: Messages Per Session (Distribution)
question: How long do sessions typically run (in messages)?
type: histogram
x: messages (binned)
y: count(sessions)
source: logs

```sql
SELECT
    session_id,
    count(*) AS messages
FROM logs
GROUP BY 1
```

```altair
alt.Chart(df).mark_bar().encode(
    x=alt.X("messages:Q", bin=alt.Bin(maxbins=15), title="Messages per session"),
    y=alt.Y("count():Q", title="Number of sessions"),
    tooltip=[alt.Tooltip("count():Q", title="Sessions")]
).properties(title="Messages per Session (Distribution)")
```

## Chart 7: Activity by Git Branch
question: Which git branches see the most activity?
type: bar
x: git_branch
y: count(*)
source: logs

```sql
SELECT
    git_branch,
    count(*) AS events
FROM logs
WHERE git_branch IS NOT NULL
GROUP BY 1
ORDER BY events DESC
```

```altair
alt.Chart(df).mark_bar().encode(
    x=alt.X("git_branch:N", sort="-y", title="Branch"),
    y=alt.Y("events:Q", title="Events"),
    tooltip=["git_branch:N", "events:Q"]
).properties(title="Activity by Git Branch")
```

## Chart 8: Stop Reason Breakdown
question: How often do turns end in a tool call vs a final answer?
type: bar
x: stop_reason
y: count(*)
source: logs

```sql
SELECT
    message__stop_reason AS stop_reason,
    count(*) AS messages
FROM logs
WHERE message__stop_reason IS NOT NULL
GROUP BY 1
ORDER BY messages DESC
```

```altair
alt.Chart(df).mark_bar().encode(
    x=alt.X("stop_reason:N", sort="-y", title="Stop reason"),
    y=alt.Y("messages:Q", title="Assistant messages"),
    tooltip=["stop_reason:N", "messages:Q"]
).properties(title="Stop Reason Breakdown")
```
