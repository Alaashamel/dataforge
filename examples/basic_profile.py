"""Example: Profile a CSV file with DataForge."""

from dataforge.core.datasource import DataSource
from dataforge.core.schema import FieldSchema, FieldType, Schema

# Example: Creating a DataSource
source = DataSource.from_file("sample.csv", name="Sample Dataset")
print(f"Source: {source.name}")
print(f"Format: {source.format}")
print(f"URI: {source.uri}")

# Example: Defining a schema manually
schema = Schema(
    fields=[
        FieldSchema(name="id", field_type=FieldType.INTEGER, nullable=False),
        FieldSchema(name="name", field_type=FieldType.STRING, nullable=False),
        FieldSchema(name="email", field_type=FieldType.STRING, nullable=True),
        FieldSchema(name="age", field_type=FieldType.INTEGER, nullable=True),
        FieldSchema(name="salary", field_type=FieldType.FLOAT, nullable=True),
    ]
)

print(f"Columns: {schema.column_names}")
print(f"Column count: {schema.column_count}")
print(f"Has 'email': {schema.has_field('email')}")
print(f"Email field: {schema.get_field('email')}")
