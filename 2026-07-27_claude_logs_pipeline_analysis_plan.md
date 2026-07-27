# Analysis Plan: claude_logs_pipeline

## Connection
pipeline: claude_logs_pipeline
dataset: claude_logs_20260727074630
destination: duckdb

## Profile Summary
| table | rows | key columns | notes |
|-------|------|-------------|-------|
| logs | 14,759 | type, session_id, timestamp, message (JSON), tool_use_result (JSON) | Covers 68 sessions, 2026-06-28 to 2026-07-27. Nested fields (`message`, `tool_use_result`, `attachment`, `origin`, `snapshot`, `backup`) are stored as raw JSON (max_table_nesting=0) to avoid schema pollution from dynamic dict keys. `cwd` reveals local filesystem paths — informational only, not used as a chart dimension. Timestamps are UTC. |

## Questions
1. [x] How has daily activity changed over the month? → Chart 1
2. [x] Which tools does Claude actually call most? → Chart 2
3. [x] How are tokens spent over time (input/output/cache)? → Chart 3
4. [x] Which model versions have been used? → Chart 4
5. [x] How many sessions are started per day? → Chart 5
6. [x] How long do sessions typically run (in messages)? → Chart 6
7. [x] What time of day is Claude Code used most? → Chart 7
8. [x] How effective is prompt caching over time? → Chart 8

## Data Gaps
(none)

## Chart 1: Daily Activity Trend
question: How has daily activity changed over the month?
type: line
x: timestamp (day)
y: count(*)
source: logs

```sql
SELECT
    date_trunc('day', timestamp) AS day,
    count(*) AS events
FROM logs
WHERE timestamp IS NOT NULL
GROUP BY 1
ORDER BY 1
```

```altair
alt.Chart(df).mark_line(point=True).encode(
    x=alt.X("day:T", title="Day"),
    y=alt.Y("events:Q", title="Events"),
    tooltip=["day:T", "events:Q"]
).properties(title="Daily Activity Trend")
```

## Chart 2: Tool Usage Breakdown
question: Which tools does Claude actually call most?
type: bar
x: count(*)
y: tool_name
source: logs (message.content tool_use blocks)

```sql
SELECT
    json_extract_string(c.value, '$.name') AS tool_name,
    count(*) AS calls
FROM logs, json_each(json_extract(message, '$.content')) AS c
WHERE type = 'assistant'
  AND json_extract_string(c.value, '$.type') = 'tool_use'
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
question: How are tokens spent over time (input/output/cache)?
type: stacked bar
x: timestamp (day)
y: sum(tokens) by token_type
source: logs (message.usage)

```sql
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
```

```altair
alt.Chart(df).mark_bar().encode(
    x=alt.X("day:T", title="Day"),
    y=alt.Y("tokens:Q", title="Tokens"),
    color=alt.Color("token_type:N", title="Token type"),
    tooltip=["day:T", "token_type:N", "tokens:Q"]
).properties(title="Token Usage Over Time")
```

## Chart 4: Model Usage Split
question: Which model versions have been used?
type: bar
x: model
y: count(*)
source: logs (message.model)

```sql
SELECT
    json_extract_string(message, '$.model') AS model,
    count(*) AS messages
FROM logs
WHERE type = 'assistant' AND json_extract_string(message, '$.model') IS NOT NULL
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

## Chart 5: Sessions Per Day
question: How many sessions are started per day?
type: bar
x: timestamp (day)
y: count(distinct session_id)
source: logs

```sql
SELECT
    date_trunc('day', timestamp) AS day,
    count(DISTINCT session_id) AS sessions
FROM logs
WHERE timestamp IS NOT NULL
GROUP BY 1
ORDER BY 1
```

```altair
alt.Chart(df).mark_bar().encode(
    x=alt.X("day:T", title="Day"),
    y=alt.Y("sessions:Q", title="Sessions"),
    tooltip=["day:T", "sessions:Q"]
).properties(title="Sessions Per Day")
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
WHERE type IN ('user', 'assistant')
GROUP BY 1
```

```altair
alt.Chart(df).mark_bar().encode(
    x=alt.X("messages:Q", bin=alt.Bin(maxbins=30), title="Messages per session"),
    y=alt.Y("count():Q", title="Number of sessions"),
    tooltip=[alt.Tooltip("count():Q", title="Sessions")]
).properties(title="Messages per Session (Distribution)")
```

## Chart 7: Activity by Hour of Day
question: What time of day is Claude Code used most?
type: bar
x: hour
y: count(*)
source: logs

```sql
SELECT
    extract(hour FROM timestamp) AS hour,
    count(*) AS events
FROM logs
WHERE timestamp IS NOT NULL
GROUP BY 1
ORDER BY 1
```

```altair
alt.Chart(df).mark_bar().encode(
    x=alt.X("hour:O", title="Hour of day (UTC)"),
    y=alt.Y("events:Q", title="Events"),
    tooltip=["hour:O", "events:Q"]
).properties(title="Activity by Hour of Day (UTC)")
```

## Chart 8: Cache Hit Efficiency Over Time
question: How effective is prompt caching over time?
type: line
x: timestamp (day)
y: cache_read_tokens as % of total input tokens
source: logs (message.usage)

```sql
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
```

```altair
alt.Chart(df).mark_line(point=True).encode(
    x=alt.X("day:T", title="Day"),
    y=alt.Y("cache_hit_pct:Q", title="Cache read % of total input tokens"),
    tooltip=["day:T", alt.Tooltip("cache_hit_pct:Q", format=".1f")]
).properties(title="Cache Hit Efficiency Over Time")
```
