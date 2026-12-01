#!/usr/bin/env python3
"""Preserve genuinely pregame exact-score picks and grade them after finals."""
import json
from pathlib import Path
from model_learning import timestamp

ROOT = Path(__file__).resolve().parents[1]


def collect(root, existing):
    records = {r['key']: r for r in existing}
    for path in sorted((root / 'data/predictions').glob('*.json')):
        forecast = json.loads(path.read_text())
        frozen = timestamp(forecast.get('generatedAt'))
        if not frozen:
            continue
        for g in forecast.get('games', []):
            start = timestamp(g.get('start'))
            exact = g.get('exactScore')
            if not start or frozen >= start or not exact or not g.get('pick'):
                continue
            a, h, p = exact['away'], exact['home'], exact['pScore']
            if (type(a) is not int or type(h) is not int or min(a, h) < 0
                    or a == h or not 0 < p <= 1):
                raise ValueError('Invalid exact-score forecast')
            if (h > a) != (g['pHome'] >= g['pAway']):
                raise ValueError('Exact score disagrees with forecast winner')
            key = f"{g['id']}:{forecast['model']}:{forecast['generatedAt']}"
            row = dict(key=key, event_id=str(g['id']), model=forecast['model'],
                       frozen_at=forecast['generatedAt'], start=g['start'],
                       modal=[h, a], modal_probability=p,
                       primary=[g['pick']['home'], g['pick']['away']])
            if key in records and records[key] != row:
                raise ValueError('Attempted rewrite of frozen exact-score pick')
            records[key] = row
    return sorted(records.values(), key=lambda r: r['key'])


def report(root, rows):
    finals = {}
    for path in sorted((root / 'data').glob('results_*.json')):
        data = json.loads(path.read_text())
        if not isinstance(data, list):
            continue
        for g in data:
            if g.get('h') is not None and g.get('a') is not None and g['h'] != g['a']:
                finals[str(g['id'])] = [g['h'], g['a']]
    # One last pregame forecast per game/model, rather than counting reruns as wins.
    latest = {}
    for r in rows:
        key = (r['event_id'], r['model'])
        if key not in latest or timestamp(r['frozen_at']) > timestamp(latest[key]['frozen_at']):
            latest[key] = r
    graded = [r for r in latest.values() if r['event_id'] in finals]
    n = len(graded)
    return dict(games=n, modal_hits=sum(r['modal'] == finals[r['event_id']] for r in graded),
                primary_hits=sum(r['primary'] == finals[r['event_id']] for r in graded),
                expected_modal_hits=sum(r['modal_probability'] for r in graded),
                policy='Last genuinely pregame forecast per event/model; final score includes OT/SO.')


if __name__ == '__main__':
    dest = ROOT / 'learning/exact-scores.json'
    previous = json.loads(dest.read_text()) if dest.exists() else []
    rows = collect(ROOT, previous)
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(json.dumps(rows, indent=2) + '\n')
    (dest.parent / 'exact-score-report.json').write_text(json.dumps(report(ROOT, rows), indent=2) + '\n')
