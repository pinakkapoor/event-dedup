"""
session-based duplicate detection — multiple identical events in the same session
"""

import pandas as pd


class SessionDuplicateStrategy:
    def __init__(self, user_col, event_col, timestamp_col, session_col='session_id'):
        self.user_col = user_col
        self.event_col = event_col
        self.timestamp_col = timestamp_col
        self.session_col = session_col

    def detect(self, df: pd.DataFrame) -> pd.Series:
        """mark events as duplicates if the same event appears multiple times
        in the same session for the same user. keeps the first occurrence."""
        if self.session_col not in df.columns:
            raise ValueError(f"session column '{self.session_col}' not found in dataframe")

        return df.duplicated(
            subset=[self.user_col, self.event_col, self.session_col],
            keep='first'
        )
