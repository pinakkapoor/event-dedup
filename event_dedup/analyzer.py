"""
main dedup analyzer — orchestrates detection strategies
"""

import pandas as pd
from typing import List, Optional

from .strategies.exact import ExactDuplicateStrategy
from .strategies.temporal import TemporalDuplicateStrategy
from .strategies.session import SessionDuplicateStrategy
from .report import DedupReport


class DedupAnalyzer:
    def __init__(self, user_col='user_id', event_col='event_name',
                 timestamp_col='timestamp', strategy='temporal',
                 temporal_window_seconds=300, session_col=None):
        self.user_col = user_col
        self.event_col = event_col
        self.timestamp_col = timestamp_col
        self.session_col = session_col

        strategies = {
            'exact': ExactDuplicateStrategy(user_col, event_col, timestamp_col),
            'temporal': TemporalDuplicateStrategy(
                user_col, event_col, timestamp_col,
                window_seconds=temporal_window_seconds
            ),
            'session': SessionDuplicateStrategy(
                user_col, event_col, timestamp_col,
                session_col=session_col or 'session_id'
            ),
        }

        if strategy not in strategies:
            raise ValueError(f"unknown strategy: {strategy}. options: {list(strategies.keys())}")

        self.strategy = strategies[strategy]
        self.strategy_name = strategy

    def analyze(self, df: pd.DataFrame) -> DedupReport:
        """run duplicate detection and return a report"""
        df = df.copy()
        df[self.timestamp_col] = pd.to_datetime(df[self.timestamp_col])
        df = df.sort_values([self.user_col, self.timestamp_col])

        # mark duplicates
        is_dup = self.strategy.detect(df)
        df['_is_duplicate'] = is_dup

        # build report
        total_events = len(df)
        dup_count = is_dup.sum()
        dup_rate = dup_count / total_events if total_events > 0 else 0

        # per-event breakdown
        event_stats = []
        for event_name, group in df.groupby(self.event_col):
            n_total = len(group)
            n_dupes = group['_is_duplicate'].sum()
            event_stats.append({
                'event': event_name,
                'total': n_total,
                'duplicates': int(n_dupes),
                'dup_rate': n_dupes / n_total if n_total > 0 else 0,
                'inflation_pct': (n_dupes / (n_total - n_dupes) * 100) if n_total > n_dupes else 0,
            })

        # timeline: duplicates per day
        df['_date'] = df[self.timestamp_col].dt.date
        daily_dupes = df.groupby('_date')['_is_duplicate'].agg(['sum', 'count'])
        daily_dupes.columns = ['duplicates', 'total']
        daily_dupes['dup_rate'] = daily_dupes['duplicates'] / daily_dupes['total']

        clean_df = df[~df['_is_duplicate']].drop(columns=['_is_duplicate', '_date'])

        return DedupReport(
            strategy=self.strategy_name,
            total_events=total_events,
            duplicate_count=int(dup_count),
            duplicate_rate=dup_rate,
            event_stats=sorted(event_stats, key=lambda x: -x['duplicates']),
            daily_stats=daily_dupes.reset_index().to_dict('records'),
            deduplicated_df=clean_df,
        )
