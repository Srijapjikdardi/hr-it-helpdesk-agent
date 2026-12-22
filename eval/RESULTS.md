# Test results

**Not run with a live model yet.** An earlier run was started without an API key, so all 10 questions stopped with a configuration error before reaching the model. Those results were removed because they did not measure the agent. The script now stops, and writes nothing, if the key is missing or a question errors.

To produce the results: set `GOOGLE_API_KEY` in `.env`, then run `python -m eval.run_eval`.

What CI checks on every push without a model: the guardrails, chunking, database tools, read-only permissions and policy search.
