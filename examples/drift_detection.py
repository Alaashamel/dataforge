"""Example: Drift detection with DataForge."""

from dataforge.core.datasource import DataSource

# Reference dataset
ref_source = DataSource.from_file("reference.csv", name="Reference")
# Current dataset
cur_source = DataSource.from_file("current.csv", name="Current")

print("Drift Detection Example")
print(f"Reference: {ref_source.name} ({ref_source.format})")
print(f"Current: {cur_source.name} ({cur_source.format})")
print()
print("This example demonstrates the intended drift analysis API.")
print("Actual implementation will be in dataforge-drift.")
