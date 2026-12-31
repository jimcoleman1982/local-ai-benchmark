# Local AI Benchmark

[Try the chart question](https://jimcoleman1982.github.io/local-ai-benchmark/) · [Setup](SETUP.md) · [Agent prompt](PROMPT.md)

Which team improved the most? The answer is easy to miss if all you do is look for the tallest bar. I built this little test so I could give several models the same assignment and check the result myself.

![A synthetic chart of tickets resolved by four teams](tickets.png)

The tool compares AI models on your own machine, records elapsed time, grades structured answers and produces a local HTML report. The included inputs are synthetic. It does not download models, connect to online AI providers, execute model output or send your documents anywhere.

## Try it in a minute

Download the [source ZIP](https://github.com/jimcoleman1982/local-ai-benchmark/archive/refs/heads/main.zip), unpack it and open a terminal in that folder. Use Python 3.10 or newer.

```sh
python3 benchmark.py --demo
```

Open the report path it prints. Windows users can run `py -3 benchmark.py --demo`. No dependencies or model required. To measure a real model, see [how to use an existing local model server](SETUP.md).

## Ask your agent

Paste this into Codex, Claude Code or Antigravity.

```text
Help me run https://github.com/jimcoleman1982/local-ai-benchmark.
Read AGENTS.md and SETUP.md. Run the offline demo and tests first.
Ask before installing software or loading models. Use my local server only.
Show me the report and explain which answers failed and why.
```

## What gets tested

| Task | What a model has to do |
| --- | --- |
| Meeting | Follow a correction and identify final commitments. |
| Pricing | Account for setup charges, temporary discounts and direct costs. |
| Records | Find the latest approved entry in a long list with near matches. |
| Schedule | Find a shared time slot across three cities. |
| Code | Predict the result of a short Python example without running it. |
| Chart | Read an image and distinguish the highest value from the biggest change. Optional with `--vision`. |

The script uses strict JSON grading. A wrong response format can cost a point. These six questions give you something concrete to compare before you add your own tests. They cannot tell you which model will be best at everything.

[Project story](https://jimcoleman.co/models) · [MIT license](LICENSE)
