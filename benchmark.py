"""Compare models on synthetic jobs through an already-running loopback server."""
import argparse
import base64
import html
import http.client
import json
import os
from pathlib import Path
import time
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
CASES = json.loads((ROOT / 'cases.json').read_text(encoding='utf8'))


def match(value, expected):
    """JSON objects ignore key order. Booleans are not numbers."""
    if isinstance(expected, dict):
        return isinstance(value, dict) and value.keys() == expected.keys() and all(
            match(value[key], target) for key, target in expected.items())
    if isinstance(expected, list):
        return isinstance(value, list) and len(value) == len(expected) and all(
            match(a, b) for a, b in zip(value, expected))
    if type(expected) in (int, float):
        return type(value) in (int, float) and value == expected
    return type(value) is type(expected) and value == expected


def check(answer, expected):
    try:
        return match(json.loads(answer), expected)
    except (TypeError, ValueError, RecursionError):
        return False


def request(port, path, payload=None):
    # No outbound server names, environment proxies or automatic redirects.
    conn = http.client.HTTPConnection('127.0.0.1', port, timeout=180)
    headers = {'Content-Type': 'application/json'}
    key = os.environ.get('BENCH_LOCAL_TOKEN')
    if key:
        headers['Authorization'] = 'Bearer ' + key
    try:
        conn.request('POST' if payload else 'GET', '/v1/' + path,
                     body=json.dumps(payload) if payload else None, headers=headers)
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError('Local server returned HTTP ' + str(response.status))
        return json.loads(response.read(4_000_000))
    finally:
        conn.close()


def query(model, task, port):
    prompt = CASES[task][0]
    if task == 'Chart':
        data = base64.b64encode((ROOT / 'tickets.png').read_bytes()).decode('ascii')
        prompt = [{'type': 'text', 'text': prompt},
                  {'type': 'image_url', 'image_url': {'url': 'data:image/png;base64,' + data}}]
    args = {'model': model, 'messages': [{'role': 'user', 'content': prompt}],
            'temperature': 0, 'max_tokens': 1024, 'stream': False}
    response = request(port, 'chat/completions', args)
    return response['choices'][0]['message']['content']


def run(models, tasks, port, demo=False):
    rows = []
    for i, model in enumerate(models):
        for j, task in enumerate(tasks):
            expected = CASES[task][1]
            before = time.monotonic()
            try:
                if demo:
                    answer = json.dumps(expected if (i+j) % 4 else None)
                else:
                    answer = query(model, task, port)
                result = 'Pass' if check(answer, expected) else 'Miss'
            except (RuntimeError, ValueError, TypeError, KeyError, OSError,
                    IndexError, http.client.HTTPException):
                result = 'Error'
            seconds = (1+i*2+j)/4 if demo else round(time.monotonic()-before, 3)
            rows.append(dict(model=model, task=task, result=result, seconds=seconds))
            print(f'{model!r}  {task:12} {result:6} {seconds:g}s', flush=True)
    return rows


def report(rows, demo, output):
    tag = 'Illustrative demo · no model was contacted' if demo else 'Local model run'
    output.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S-%f')
    dest = output / stamp
    dest.mkdir()
    (dest / 'scores.json').write_text(json.dumps({'run':tag, 'rows':rows}, indent=2), encoding='utf8')
    title = 'Local AI Benchmark'
    body = f"""<!doctype html><html lang="en"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{title}</title><style>body{{margin:5% auto;width:min(91%,820px);font:17px/1.55 system-ui;color:#20344a}}
    h1,h2{{letter-spacing:-.04em}}table{{width:100%;border-collapse:collapse}}td,th{{padding:10px;text-align:left;border-bottom:1px solid #dde6ed}}
    .Pass{{color:#06735c}}.Error,.Miss{{color:#a63622}}h2{{overflow-wrap:anywhere}}</style>
    <p>{tag} · {stamp[:8]} UTC</p><h1>{title}</h1>
    <p>A miss includes replies outside the requested JSON format. Errors indicate a failed request or an unexpected response. The time includes any model loading.</p>"""
    for model in dict.fromkeys(row['model'] for row in rows):
        subset = [row for row in rows if row['model']==model]
        passed = sum(r['result']=='Pass' for r in subset)
        elapsed = sum(r['seconds'] for r in subset)
        body += f"<h2>{html.escape(model)}</h2><p>{passed} of {len(subset)} passed · {elapsed:.2f} seconds in total</p>"
        body += '<table><tr><th>Task</th><th>Score</th><th>Seconds</th></tr>'
        for r in subset:
            body += "<tr><td>{task}</td><td class='{result}'>{result}</td><td>{seconds:.3f}</td></tr>".format(**r)
        body += '</table>'
    (dest / 'index.html').write_text(body + '</html>', encoding='utf8')
    return dest / 'index.html'


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument('--demo', action='store_true', help='No model or network required')
    mode.add_argument('--list', action='store_true', help='Show model IDs from a local server')
    mode.add_argument('--model', action='append', help='Exact model ID. Repeat to compare.')
    ap.add_argument('--port', type=int, default=1234)
    ap.add_argument('--task', action='append', choices=list(CASES))
    ap.add_argument('--vision', action='store_true', help='Include the image task')
    ap.add_argument('--output', type=Path, default=ROOT/'results')
    args = ap.parse_args()
    if not 1 <= args.port <= 65535:
        ap.error('Choose a local port between 1 and 65535.')
    if args.list:
        try:
            for model in request(args.port, 'models')['data']:
                print(json.dumps(model['id'], ensure_ascii=True))
        except (KeyError, TypeError, RuntimeError, ValueError, OSError, http.client.HTTPException):
            ap.error('Cannot list models. Check the local server, port and authentication in SETUP.md.')
        return 0
    tasks = list(dict.fromkeys(args.task or CASES))
    if not args.demo and not args.vision:
        if args.task and 'Chart' in tasks:
            ap.error('The Chart task needs --vision.')
        tasks = [task for task in tasks if task != 'Chart']
    models = ['Sample A','Sample B'] if args.demo else list(dict.fromkeys(args.model))
    rows = run(models, tasks, args.port, args.demo)
    print('Report:', report(rows, args.demo, args.output))
    return int(any(r['result']=='Error' for r in rows))


if __name__ == '__main__':
    raise SystemExit(main())
