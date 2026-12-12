# CoinGecko integration

Base URL: https://pro-api.coingecko.com/api/v3. Authentication uses x-cg-pro-api-key from COINGECKO_API_KEY or CG_PRO_API_KEY (legacy local environment-file fallback also exists).

| Endpoint | Purpose |
|---|---|
| /coins/list | Coin IDs and Solana platform addresses |
| /coins/categories/list | Discover options/derivatives categories |
| /coins/markets | Paginated category membership |
| /coins/{id}/market_chart | USD historical daily prices, 180 days or optional maximum history |

SOL is an explicit synthetic underlying; extended history can resolve ORE by name, symbol and Solana platform. Category candidates remain unverified. UTC midnight positive finite prices are retained; consecutive history is required for volatility. Historical scenarios use only prior closes at entry. Discovery retries rate limits with bounded delays; extended history stops on authorization/rate-limit errors and after 25 requests. Raw paid data and credentials are not distributed here. CoinGecko supplies underlying market data, not executable options premiums.

The optional `liquidity.py` collector uses `/onchain/networks/solana/tokens/{mint}/pools` (first page, up to ten assets per invocation). Pool reserves and 24-hour volume are shown individually, not summed as market-wide liquidity. Missing data is explicitly unavailable. No requests occur from browser visitors.
