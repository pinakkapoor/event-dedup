"""
exact duplicate detection — identical (user, event, timestamp)
"""

import pandas as pd


class ExactDuplicateStrategy:
    def __init__(self, user_col, event_col, timestamp_col):
        self.user_col = user_col
        self.event_col = event_col
        self.timestamp_col = timestamp_col

    def detect(self, df: pd.DataFrame) -> pd.Series:
        """returns boolean series — True for duplicate rows"""
        return df.duplicated(
            subset=[self.user_col, self.event_col, self.timestamp_col],
            keep='first'
        )
