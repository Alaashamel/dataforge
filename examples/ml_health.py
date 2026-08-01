"""Example: ML dataset health check with DataForge."""

from dataforge.core.datasource import DataSource
from dataforge.core.schema import FieldSchema, FieldType, Schema

# Define ML dataset schema
schema = Schema(
    fields=[
        FieldSchema(name="feature_1", field_type=FieldType.FLOAT, nullable=True),
        FieldSchema(name="feature_2", field_type=FieldType.CATEGORICAL, nullable=True),
        FieldSchema(name="target", field_type=FieldType.STRING, nullable=False),
    ]
)

source = DataSource.from_file("ml_dataset.csv", name="Training Data")

print("ML Health Check Example")
print(f"Dataset: {source.name}")
print("Target: target")
print(f"Features: {schema.column_names}")
print()
print("This example demonstrates the intended ML health analysis API.")
print("Actual implementation will be in dataforge-ml.")
