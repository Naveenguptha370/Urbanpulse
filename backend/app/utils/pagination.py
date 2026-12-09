"""Shared pagination helper."""


def compute_offset(page: int, page_size: int) -> int:
    """Return zero-based SQL offset for 1-based page."""
    return max(0, (page - 1) * page_size)
