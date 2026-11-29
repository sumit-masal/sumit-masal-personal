# Pop Culture Pulse dbt Project

The transformation layer for Pop Culture Pulse's Wikimedia pageview data.

The Streamlit experience reads the publishable DuckDB demo database in
`../data/processed/`.

To refresh data locally, configure a `pop_culture_pulse` DuckDB profile in your
personal `profiles.yml`, then run `dbt build` from this folder.
