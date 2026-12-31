import os
import pyarrow as pa
import pyarrow.parquet as pq
import pandas as pd

arr = pa.array([10, 20, 30, 40, 50])
print(arr)
print(arr.type)

arr = pa.array([10, 20, 30], type=pa.int32())
print(arr.type)
print(arr.nbytes)

schema = pa.schema([
    pa.field("EmployeeId", pa.int32(), nullable=False),
    pa.field("Name", pa.string()),
    pa.field("Salary", pa.float64())
])
print(schema)

batch = pa.record_batch([
    pa.array([101, 102, 103], type=pa.int32()),
    pa.array(["Rahul", "Ahmed", "Priya"]),
    pa.array([50000, 60000, 70000], type=pa.float64())
], schema=schema)

batch2 = pa.record_batch([
    pa.array([104, 105], type=pa.int32()),
    pa.array(["Sneha", "Arjun"]),
    pa.array([80000, 90000], type=pa.float64())
], schema=schema)

table = pa.Table.from_batches([batch, batch2])
print(table.num_rows)

data = {
    "EmployeeId": [101, 102, 103, 104, 105],
    "Name": ["Rahul", "Ahmed", "Priya", "Sneha", "Arjun"],
    "Department": ["IT", "HR", "IT", "Finance", "HR"],
    "Salary": [50000, 40000, 70000, 60000, 35000]
}

table = pa.table(data)
print(table)

schema = pa.schema([
    pa.field("EmployeeId", pa.int32(), nullable=False),
    pa.field("Name", pa.string()),
    pa.field("Department", pa.string()),
    pa.field("Salary", pa.float64())
])

table = pa.table(data, schema=schema)
print(table.schema)

pq.write_table(table, "employees.parquet")

result = pq.read_table(
    "employees.parquet",
    filters=[("Salary", ">", 50000)]
)
print(result.to_pandas())

table.to_pandas().to_csv("employees.csv", index=False)
pq.write_table(table, "none.parquet", compression="none")
pq.write_table(table, "snappy.parquet", compression="snappy")
pq.write_table(table, "gzip.parquet", compression="gzip")
pq.write_table(table, "zstd.parquet", compression="zstd")

files = [
    "employees.csv",
    "none.parquet",
    "snappy.parquet",
    "gzip.parquet",
    "zstd.parquet"
]

for file in files:
    size_bytes = os.path.getsize(file)
    size_mib = size_bytes / (1024 * 1024)
    print(f"{file}: {size_bytes} bytes ({round(size_mib, 2)} MiB)")

pq.write_to_dataset(
    table,
    root_path="employees_dataset",
    partition_cols=["Department"],
    compression="snappy",
    basename_template="part-{i}.parquet"
)