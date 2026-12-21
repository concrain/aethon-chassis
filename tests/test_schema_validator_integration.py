"""Integration test: schema-validator through chassis import path.

Verifies that validate, load_schema, and ValidationResult work correctly
when imported via aethon_chassis rather than aethon_schema_validator directly.
"""

import json
from pathlib import Path

import pytest


@pytest.fixture()
def simple_schema(tmp_path: Path) -> Path:
    """Create a minimal JSON Schema file for testing."""
    schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": "test-integration-schema",
        "type": "object",
        "required": ["name", "value"],
        "properties": {
            "name": {"type": "string"},
            "value": {"type": "integer"},
        },
        "additionalProperties": False,
    }
    schema_path = tmp_path / "test-schema.json"
    schema_path.write_text(json.dumps(schema))
    return schema_path


class TestChassisSchemaValidatorIntegration:
    """Validate good/bad data through the chassis import path."""

    def test_imports_resolve(self):
        """validate, load_schema, ValidationResult importable from chassis."""
        from aethon_chassis import ValidationResult, load_schema, validate

        assert callable(validate)
        assert callable(load_schema)
        assert ValidationResult is not None

    def test_valid_data_passes(self, simple_schema: Path):
        """Good data returns valid=True through chassis path."""
        from aethon_chassis import ValidationResult, load_schema, validate

        schema = load_schema(simple_schema)
        result = validate({"name": "test", "value": 42}, schema)

        assert isinstance(result, ValidationResult)
        assert result.valid is True
        assert result.errors == []
        assert result.schema_id == "test-integration-schema"

    def test_invalid_data_fails(self, simple_schema: Path):
        """Bad data returns valid=False with error messages through chassis path."""
        from aethon_chassis import ValidationResult, load_schema, validate

        schema = load_schema(simple_schema)
        result = validate({"name": 123, "value": "not-an-int"}, schema)

        assert isinstance(result, ValidationResult)
        assert result.valid is False
        assert len(result.errors) > 0

    def test_missing_required_field(self, simple_schema: Path):
        """Missing required field is caught through chassis path."""
        from aethon_chassis import load_schema, validate

        schema = load_schema(simple_schema)
        result = validate({"name": "test"}, schema)

        assert result.valid is False
        assert any("value" in e for e in result.errors)

    def test_extra_field_rejected(self, simple_schema: Path):
        """Additional properties are rejected through chassis path."""
        from aethon_chassis import load_schema, validate

        schema = load_schema(simple_schema)
        result = validate({"name": "test", "value": 1, "extra": True}, schema)

        assert result.valid is False

    def test_identity_with_source_package(self):
        """Chassis re-exports are the same objects as source package exports."""
        import aethon_schema_validator

        import aethon_chassis

        assert aethon_chassis.validate is aethon_schema_validator.validate
        assert aethon_chassis.load_schema is aethon_schema_validator.load_schema
        assert (
            aethon_chassis.ValidationResult is aethon_schema_validator.ValidationResult
        )
