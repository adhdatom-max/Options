# Architecture

CoinGecko Pro → discover.py / history.py → local research JSON → historical.py + engine.py → cache.py → atomic snapshot → serve.py → index.html.

Optional local Sol Ping & Echo SQLite sources → radar.py (read-only, seven-day headline matching) → cache.py → optional local Ollama llama3.2:3b notes → /radar. AI does not calculate premiums. observe.py separately imports normalized timestamped observations into SQLite and settles hypothetical outcomes against historical closes.

HTTP routes: / (UI), /data (research), /radar (event context), /status (cache timestamp). Cache refresh is throttled to 15 minutes and protected by a file lock. The original server binds localhost; serve-docker.py binds 172.17.0.1 for the deployment-specific Docker gateway. Use the localhost server for local development. The included shell scripts are legacy deployment helpers with host-specific assumptions, not required for local setup. The public deployment uses a Cloudflare tunnel; do not expose the backend broadly.
