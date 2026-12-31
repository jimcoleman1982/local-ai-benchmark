# Set up Local AI Benchmark

Use Python 3.10 or newer on macOS, Linux or Windows. Everything in the runner uses the standard library. A model runtime is only needed for actual inference.

1. [Download the ZIP](https://github.com/jimcoleman1982/local-ai-benchmark/archive/refs/heads/main.zip) and extract it, or clone the repository.
2. Open Terminal or PowerShell inside that folder. On Windows replace `python3` with `py -3`.
3. Run the commands below. The tests include a mock server on a random local port. The demo needs no server.

```sh
python3 --version
python3 benchmark.py --demo
python3 -m unittest discover -s tests
```

Open the printed **results/.../index.html**. The offline demo deliberately contains some misses for two fictional models. Your own runs get separate folders and a scores.json file. Scores do not contain raw replies.

## Use your own models

In [LM Studio](https://lmstudio.ai/docs/developer/openai-compat), choose a local chat model that fits your hardware. Enable its local server on loopback. Keep network sharing off. The runner talks only to 127.0.0.1 and defaults to port 1234. You can also use another local server offering compatible /v1/models and /v1/chat/completions endpoints. Check that the server itself runs inference locally and has no remote forwarding or tools configured.

```sh
python3 benchmark.py --list
python3 benchmark.py --model "MODEL_ID" --task Meeting
python3 benchmark.py --model "MODEL_ID" --model "OTHER_ID"
```

Replace the placeholders with the identifiers from the list. You don't need to include the quotation marks from the list twice. A request can trigger model loading. Try one model at a time on a smaller machine. If needed append `--port 8080` to each command for a different local port. If the server requires authentication, set BENCH_LOCAL_TOKEN in your own environment through your normal secrets manager. Leave it unset otherwise.

For a vision-capable model add `--vision` to include the chart. Use `--task Chart --vision` to test just that part. The same sample image accompanies each chart request. For a closer comparison use the same tasks, model versions, temperature, machine and load conditions. A cold first run and a warm second run can differ substantially.

## Reading a result

- **Pass** means the response parsed as JSON and matched the answer. Object key order does not matter. Arrays must be in order.
- **Miss** includes a wrong answer, extra commentary or a fenced code block. A model might understand the question and still miss the requested format.
- **Error** means a request failed, timed out or returned an unexpected structure. Check server readiness, model ID, port and authentication. Try just Meeting before retrying the whole run. Long reasoning replies may exceed the 1,024-token response limit.
- The clock includes server and model loading time. Each task runs once. This is a smoke test for your workloads, not a scientific ranking.

## Customize or remove

Edit a copy of cases.json. Each entry is a task name paired with a prompt and a JSON answer key. Use invented data, keep the required output shape explicit and verify your expected answer independently. The name Chart is reserved for the included image task. Keep your results private.

There are no scheduled jobs. The script never starts or stops a model server. Close the report, remove any results you generated and delete the extracted folder to remove the tool. If you started a server for this test, stop it through its own controls.
