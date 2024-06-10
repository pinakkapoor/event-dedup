"""
dedup analysis report
"""

from dataclasses import dataclass, field
from typing import List, Dict
import json

import pandas as pd


@dataclass
class DedupReport:
    strategy: str
    total_events: int
    duplicate_count: int
    duplicate_rate: float
    event_stats: List[Dict]
    daily_stats: List[Dict]
    deduplicated_df: pd.DataFrame = field(repr=False)

    @property
    def inflation_pct(self) -> float:
        """how much are metrics inflated by duplicates?"""
        clean_count = self.total_events - self.duplicate_count
        if clean_count == 0:
            return 0
        return (self.duplicate_count / clean_count) * 100

    def print_summary(self):
        print(f"\n=== Duplicate Analysis Report ===")
        print(f"strategy:    {self.strategy}")
        print(f"total events: {self.total_events:,}")
        print(f"duplicates:  {self.duplicate_count:,} ({self.duplicate_rate:.2%})")
        print(f"inflation:   {self.inflation_pct:.1f}% (your metrics are this much overstated)")

        print(f"\n--- by event type ---")
        print(f"{'event':30s}  {'total':>8}  {'dupes':>8}  {'rate':>8}  {'inflation':>10}")
        for stat in self.event_stats:
            print(f"{stat['event']:30s}  {stat['total']:>8,}  {stat['duplicates']:>8,}  "
                  f"{stat['dup_rate']:>7.2%}  {stat['inflation_pct']:>9.1f}%")

    def to_json(self, filepath=None):
        """export report as JSON (excludes the dataframe)"""
        data = {
            'strategy': self.strategy,
            'total_events': self.total_events,
            'duplicate_count': self.duplicate_count,
            'duplicate_rate': self.duplicate_rate,
            'inflation_pct': self.inflation_pct,
            'event_stats': self.event_stats,
        }
        if filepath:
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=2, default=str)
        return data
