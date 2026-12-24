# Shared starter code | Reviewer: Abdul Razzaq. Coordinate interface changes before editing.
"""Development-only sentinel. A missing implementation must never imply success."""

from cc.db import Rejected


class Pending(Rejected):
    def __init__(self, feature):
        super().__init__(f"Starter project: {feature} is awaiting implementation.", 501)
