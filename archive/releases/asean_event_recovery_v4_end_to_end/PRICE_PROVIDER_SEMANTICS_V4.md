# Price Provider Semantics V4

The frozen Yahoo cache was acquired with `auto_adjust=False`, retaining raw OHLC, `Adj Close`, dividends, and splits. [Yahoo Help](https://help.yahoo.com/kb/SLN28256.html) documents Adjusted Close as reflecting applicable split and dividend-distribution adjustments. [yfinance history documentation](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html) documents the history/action interface, but yfinance is not an exchange or official action authority.

V4 therefore uses Yahoo only as a documented vendor-adjusted proof of concept. Cross-source comparisons against canonical V8 raw rows are diagnostic and may not be independent.

Philippine repository sources expose raw/unadjusted histories and the Yahoo requests are unavailable. Vietnam caches expose OHLC, but their adjustment semantics are unverified and the canonical series contains a proven local-vnstock/Yahoo splice. Those markets remain blocked. The analysis claim is adjusted **price-level** recovery only; no total-return or shareholder-wealth claim is authorized.
