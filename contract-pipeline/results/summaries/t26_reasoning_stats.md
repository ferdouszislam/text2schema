# T26 reasoning runs: cost and failures (tuning split)

| run | contract calls (uncached, ok) | mean latency s | mean output tokens | errors | gold pass no_nn | no_nn on items with a contract (n) |
|---|---|---|---|---|---|---|
| tune-base | 0 | 0.0 | 0 | contract extraction failed 2 | 0.380 | 0.388 (98) |
| tune-t8-reason | 97 | 218.9 | 7268 | LLMTimeoutError 3 | 0.260 | 0.268 (97) |
| tune-t15-reason-cite | 88 | 259.8 | 9610 | LLMResponseError 12 | 0.300 | 0.341 (88) |
| tune-t16-cite | 100 | 35.2 | 893 | contract extraction failed 1 | 0.310 | 0.313 (99) |
| tune-t17-reason-narrow | 62 | 239.3 | 8223 | LLMResponseError 38 | 0.240 | 0.387 (62) |
| tune-t18-narrow | 100 | 29.3 | 1027 | contract extraction failed 2 | 0.360 | 0.367 (98) |
| tune-t19-reason-names | 24 | 260.3 | 8929 | LLMResponseError 14 | 0.350 | 0.407 (86) |
| tune-t11-names | 0 | 0.0 | 0 | contract extraction failed 2 | 0.430 | 0.439 (98) |
