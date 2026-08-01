"""Example: Validation suite with DataForge."""

from dataforge.core.schema import FieldSchema, FieldType, Schema

# Define a dataset schema
schema = Schema(
    fields=[
        FieldSchema(name="customer_id", field_type=FieldType.INTEGER, nullable=False),
        FieldSchema(name="email", field_type=FieldType.STRING, nullable=False),
        FieldSchema(name="age", field_type=FieldType.INTEGER, nullable=True),
        FieldSchema(name="signup_date", field_type=FieldType.DATE, nullable=False),
    ]
)

# Example validation rules (conceptual - actual DSL to be implemented)
print("Validation Suite: Customer Dataset")
print("Rules:")
print("  - customer_id: NOT NULL")
print("  - email: UNIQUE, MATCHES regex")
print("  - age: BETWEEN 18 AND 80")
print("  - signup_date: NOT NULL")
print()
print("This example demonstrates the intended validation DSL.")
print("Actual implementation will be in dataforge-validation.")
