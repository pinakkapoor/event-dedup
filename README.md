# event-dedup

found an 8% data inflation bug at work caused by duplicate event logging. the root cause was a client SDK firing events twice on page reload. this is the general-purpose version of the detection tool i built to find and measure that kind of thing.

give it a stream of analytics events, it identifies duplicates using multiple strategies, and tells you how much your metrics are inflated.

## install

```
pip install -e .
```

## usage

```python
from event_dedup import DedupAnalyzer

analyzer = DedupAnalyzer(
    user_col='user_id',
    event_col='event_name',
    timestamp_col='timestamp',
)

# analyze a dataframe of events
report = analyzer.analyze(events_df)
report.print_summary()

# get the deduplicated dataframe
clean_df = report.deduplicated_df
```

## detection strategies

- **exact** — identical (user, event, timestamp) tuples
- **temporal** — same user + event within a configurable time window (default: 5 min)
- **session** — multiple identical events in the same session
- **fingerprint** — hash-based matching on event properties

## what you get

- duplicate count and rate per event type
- estimated metric inflation (how much your counts/sums are overstated)
- timeline of when duplicates started (useful for pinpointing broken deploys)
- clean dataframe with duplicates removed

## cli

```bash
python -m event_dedup analyze events.csv --strategy temporal --window 300
python -m event_dedup report events.csv --output report.json
```
