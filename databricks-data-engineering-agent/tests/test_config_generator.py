"""Tests for the Metadata Config Generator."""

from skills.medallion_pipelines.config_generator import (
    to_snake_case,
    MetadataConfigGenerator,
    PK_PATTERNS,
    WATERMARK_PATTERNS,
    PII_PATTERNS,
    ACTIVE_FILTER_PATTERNS,
)


def test_to_snake_case():
    assert to_snake_case("ModifiedDateTime") == "modified_date_time"
    assert to_snake_case("source_table") == "source_table"
    assert to_snake_case("IsDelete") == "is_delete"
    assert to_snake_case("OrderID") == "order_id"
    assert to_snake_case("XMLParser") == "xml_parser"


def test_pk_patterns():
    assert PK_PATTERNS.match("id")
    assert PK_PATTERNS.match("order_id")
    assert PK_PATTERNS.match("pk")
    assert PK_PATTERNS.match("customer_pk")
    assert not PK_PATTERNS.match("identity_name")
    assert not PK_PATTERNS.match("video")


def test_watermark_patterns():
    assert WATERMARK_PATTERNS.match("ModifiedDateTime")
    assert WATERMARK_PATTERNS.match("updated_at")
    assert WATERMARK_PATTERNS.match("last_changed")
    assert not WATERMARK_PATTERNS.match("created_at")
    assert not WATERMARK_PATTERNS.match("name")


def test_pii_patterns():
    assert PII_PATTERNS.search("email_address")
    assert PII_PATTERNS.search("mobile_no")
    assert PII_PATTERNS.search("aadharno")
    assert PII_PATTERNS.search("pan_number")
    assert not PII_PATTERNS.search("order_status")


def test_active_filter_patterns():
    assert ACTIVE_FILTER_PATTERNS.match("IsDelete")
    assert ACTIVE_FILTER_PATTERNS.match("is_active")
    assert ACTIVE_FILTER_PATTERNS.match("is_deleted")
    assert ACTIVE_FILTER_PATTERNS.match("soft_delete")
    assert not ACTIVE_FILTER_PATTERNS.match("delete_reason")
