# Architecture

```mermaid
flowchart TD
A[US public flight files] --> B[Python: download and check]
B --> C[DuckDB and dbt: routes in UTC]
C --> D[LightGBM: delay and risk]
C --> E[Simulator: follow each delay]
D --> F[OR-Tools: choose ten swaps]
E --> F
F --> G[FastAPI: local API]
F --> H[Power BI report]
F --> I[Five prepared days]
I --> J[Streamlit demo online]
```

## Why these choices

| Choice | Reason | Alternative |
| --- | --- | --- |
| DuckDB | 7 million flights on a laptop, no server | PostgreSQL, heavier for analysis |
| dbt | Tested and documented SQL | Separate SQL scripts |
| LightGBM | Fast and strong on tables | Neural network, harder to justify |
| OR-Tools | Finds the best set of swaps and proves it | Sorting by gain, which can block better swaps |
| Prepared days | The demo needs no database, so it stays small and cheap | A 2.6 GB database online |
| Streamlit Community Cloud | Free, and updated at each push | Paid server, which never sleeps |