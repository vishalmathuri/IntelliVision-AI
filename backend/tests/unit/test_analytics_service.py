"""Tests for analytics aggregation helpers."""

from app.services.analytics_service import _count_items


def test_count_items_calculates_percentages():
    result = _count_items(
        [
            ("invoice", 6),
            ("contract", 3),
            ("resume", 1),
        ]
    )

    assert result == [
        {"name": "invoice", "count": 6, "percentage": 60.0},
        {"name": "contract", "count": 3, "percentage": 30.0},
        {"name": "resume", "count": 1, "percentage": 10.0},
    ]


def test_count_items_handles_empty_results():
    assert _count_items([]) == []


def test_count_items_handles_zero_counts():
    result = _count_items([("unknown", 0)])

    assert result == [{"name": "unknown", "count": 0, "percentage": 0.0}]


def test_count_items_handles_missing_group_name():
    result = _count_items([(None, 2)])

    assert result[0]["name"] == "unknown"
    assert result[0]["count"] == 2
    assert result[0]["percentage"] == 100.0
