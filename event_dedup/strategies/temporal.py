"""
temporal duplicate detection — same user+event within a time window
this catches the most common case: client SDK firing the same event
twice within seconds due to page reload, double-click, etc.
"""

import pandas as pd
import numpy as np


class TemporalDuplicateStrategy:
    def __init__(self, user_col, event_col, timestamp_col, window_seconds=300):
        self.user_col = user_col
        self.event_col = event_col
        self.timestamp_col = timestamp_col
        self.window = pd.Timedelta(seconds=window_seconds)

    def detect(self, df: pd.DataFrame) -> pd.Series:
        """
        mark events as duplicates if the same (user, event) pair
        occurred within `window` seconds of a previous event.
        keeps the first occurrence, marks subsequent ones as dupes.
        """
        is_dup = pd.Series(False, index=df.index)

        for (user, event), group in df.groupby([self.user_col, self.event_col]):
            if len(group) < 2:
                continue

            timestamps = group[self.timestamp_col].values
            for i in range(1, len(timestamps)):
                time_diff = pd.Timedelta(timestamps[i] - timestamps[i - 1])
                if time_diff <= self.window:
                    is_dup.iloc[group.index[i]] = True

        return is_dup
