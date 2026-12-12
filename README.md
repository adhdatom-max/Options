# Options

**[Watch the hackathon demo](https://youtu.be/psybiYqQUaA)**

An educational options scenario and risk research tool for Solana assets, powered by CoinGecko. Built by ArtemisInk for the Long Tail hackathon.

**[Live demo](https://options.solplenum.vip/)** · [Architecture](ARCHITECTURE.md) · [CoinGecko integration](COINGECKO.md)

[![Tests](https://github.com/adhdatom-max/Options/actions/workflows/ci.yml/badge.svg)](https://github.com/adhdatom-max/Options/actions/workflows/ci.yml)

Options makes volatility and hypothetical options payoffs accessible even when executable options markets are not verified. Discover Solana assets in CoinGecko options/derivatives categories, explore synthetic calls, puts, straddles and strangles, and compare historical windows with recent event context. No wallet, order execution or live options quotes.

## Learn before risking capital

Compare hypothetical payoffs, premium at risk, break-even points and volatility across scenarios before considering real positions. Thin liquidity can make theoretical prices misleading or impossible to execute. Options is a research and education tool, not an execution venue.

## Run locally
Python 3.10+ on Linux or macOS; standard library only. Run from the repository root:

```sh
python3 -m unittest discover -v
python3 -m compileall -q .
export COINGECKO_API_KEY=YOUR_OWN_PRO_KEY
python3 discover.py
python3 cache.py --force
python3 serve.py --port 8788
```

Open http://127.0.0.1:8788/. Use your own CoinGecko Pro key; never commit it. Discovery makes paid API requests. Tests are offline. Optional event databases and Ollama are not required for pricing; radar reports missing sources. Generated research and caches are excluded. The first discovery run must complete sufficiently to create research/status.json before refreshing the cache. `history.py` is an optional extended-history collector with a 25-request cap and a hard stop on 1 January 2027 UTC in this snapshot.

## Method and limitations
European Black–Scholes scenarios with zero interest rates, 30 daily log returns annualised using 365 days, and 7/14/30-day expiries. Calls and puts are at the money; strangles use strikes ±5%. Historical windows overlap and are not independent trials. Historical fallback may use older data. Category membership is not proof of an options market. Premiums are model outputs, not executable quotes; liquidity, slippage and real fees are not modelled in historical windows. The separate observation engine uses an illustrative 2% premium-based cost. Headline matches are not verified causal links; optional AI notes are unverified commentary. Not investment advice.

## Development
See [CONTRIBUTING.md](CONTRIBUTING.md), [AI_POLICY.md](AI_POLICY.md) and [SECURITY.md](SECURITY.md). Released under the [MIT licence](LICENSE).

## How CoinGecko API is used
CoinGecko Pro supplies asset discovery, derivatives category membership and daily USD price history. These prices drive realised volatility and synthetic option premiums, rather than merely decorating the interface. See [endpoint details](COINGECKO.md).

## How Solana is used
Discovery selects assets with Solana mint addresses from CoinGecko platform metadata, with SOL as an explicit research underlying. This release does not connect wallets, execute transactions or independently query Solana on-chain pools. A separate development collector has verified all 17 registry mints and the owning programs of 16 candidate USDC pools using public Solana RPC. GeckoTerminal indexed daily candles are being backfilled locally. This collector is not yet included in this repository or connected to the pricing engine; independent swap decoding and historical fallback remain pending.

## Hackathon development
The Phoenix Options v0.4 source snapshot was published on 12 December 2026 during the Long Tail build window. The repository includes discovery, pricing, historical scenarios, event radar and automated tests. Earlier development dates are not established by this initial Git commit.
