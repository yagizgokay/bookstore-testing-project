"""Controlled mutation experiment runner.

Each mutant is applied to a *temporary copy* of the project (bookstore/ and
tests/), so the working tree is never modified and the baseline is restored
automatically after every run. One mutation per run.

Usage (from bookstore_project/):
    python tools/mutation/run_mutation.py --suite starter  --label starter
    python tools/mutation/run_mutation.py --suite expanded --label expanded

Writes evidence/mutation/<label>.json and <label>.md.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SUITES = {
    'starter': ['tests/test_starter.py'],
    # example-based suite only (starter + Phase A tests)
    'examples': ['tests/test_starter.py', 'tests/test_pricing.py',
                 'tests/test_orders.py'],
    # property-based tests only (Hypothesis)
    'properties': ['tests/test_properties.py'],
    # everything under tests/ (examples + properties after round 1)
    'expanded': ['tests'],
}
TIMEOUT_S = 60


def run_pytest(workdir, targets):
    cmd = [sys.executable, '-m', 'pytest', '-q', '-rfE', '-p', 'no:cacheprovider',
           '-p', 'no:randomly', *targets]
    try:
        p = subprocess.run(cmd, cwd=workdir, capture_output=True, text=True,
                           timeout=TIMEOUT_S, env={'PYTHONDONTWRITEBYTECODE': '1',
                                                   'PATH': '/usr/bin:/bin'})
    except subprocess.TimeoutExpired:
        return 'timeout', [], ''
    out = p.stdout + p.stderr
    failed = sorted(set(re.findall(r'^(?:FAILED|ERROR) (\S+)', out, re.M)))
    return p.returncode, failed, out


def classify(rc, failed, mutant):
    if rc == 'timeout':
        return 'timeout'
    if rc == 0:
        return 'equivalent' if mutant.get('equivalent') else 'survived'
    if rc == 1 and failed:
        return 'killed'
    return 'invalid'  # collection/syntax/usage error: mutant cannot be tested


def make_copy(dst):
    shutil.copytree(ROOT / 'bookstore', dst / 'bookstore')
    shutil.copytree(ROOT / 'tests', dst / 'tests')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--suite', choices=SUITES, required=True)
    ap.add_argument('--label', required=True)
    ap.add_argument('--mutants', default=str(ROOT / 'tools/mutation/mutants.json'))
    args = ap.parse_args()
    targets = SUITES[args.suite]
    mutants = json.loads(Path(args.mutants).read_text())

    # Baseline must pass, otherwise "killed" would be meaningless.
    with tempfile.TemporaryDirectory() as d:
        make_copy(Path(d))
        rc, failed, out = run_pytest(d, targets)
    if rc != 0:
        sys.exit(f'Baseline does not pass (rc={rc}); fix it first.\n{out}')

    results = []
    for m in mutants:
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            make_copy(d)
            src = d / m['file']
            lines = src.read_text().splitlines(keepends=True)
            line = lines[m['line'] - 1]
            if line.count(m['original']) != 1:
                status, failed, rc = 'invalid', [], 'not-applied'
            else:
                lines[m['line'] - 1] = line.replace(m['original'], m['mutant'])
                src.write_text(''.join(lines))
                t0 = time.time()
                rc, failed, out = run_pytest(d, targets)
                status = classify(rc, failed, m)
                if status == 'killed' and m.get('equivalent'):
                    status = 'killed (marked equivalent: re-check!)'
        results.append({**m, 'status': status, 'exit_code': rc,
                        'killing_tests': failed})
        print(f"{m['id']}: {status} ({len(failed)} failing tests)")

    killed = sum(r['status'] == 'killed' for r in results)
    survived = sum(r['status'] == 'survived' for r in results)
    counts = {s: sum(r['status'] == s for r in results)
              for s in ('killed', 'survived', 'equivalent', 'invalid', 'timeout')}
    score = 100 * killed / (killed + survived) if killed + survived else None
    summary = {'suite': args.suite, 'targets': targets,
               'commit': subprocess.run(['git', 'rev-parse', '--short', 'HEAD'],
                                        cwd=ROOT, capture_output=True,
                                        text=True).stdout.strip(),
               'date': time.strftime('%Y-%m-%d %H:%M %Z'), 'python': sys.version.split()[0],
               'counts': counts, 'mutation_score_percent': score}

    outdir = ROOT / 'evidence/mutation'
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / f'{args.label}.json').write_text(
        json.dumps({'summary': summary, 'results': results}, indent=2))

    md = [f"# Mutation run: {args.label}", '',
          f"- Suite: `{args.suite}` ({' '.join(targets)})",
          f"- Code under test: corrected implementation, commit `{summary['commit']}`",
          f"- Date: {summary['date']}, Python {summary['python']}",
          f"- Counts: {counts}",
          f"- Mutation score = killed / (killed + non-equivalent survived) = "
          f"{killed} / ({killed} + {survived}) = "
          + (f"**{score:.1f}%**" if score is not None else 'n/a'), '',
          '| ID | File:line | Op | Original | Mutant | Outcome | Killing tests |',
          '|---|---|---|---|---|---|---|']
    for r in results:
        if r['status'] == 'invalid':
            kt = 'build/collection error: ' + ', '.join(r['killing_tests'])
        else:
            kt = '<br>'.join(t.split('::', 1)[-1] for t in r['killing_tests']) or '–'
        md.append(f"| {r['id']} | {r['file'].split('/')[-1]}:{r['line']} | {r['operator']} | "
                  f"`{r['original']}` | `{r['mutant']}` | {r['status']} | {kt} |")
    (outdir / f'{args.label}.md').write_text('\n'.join(md) + '\n')
    print(f"score={score} counts={counts}")


if __name__ == '__main__':
    main()
