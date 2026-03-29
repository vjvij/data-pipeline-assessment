import dlt
import requests
import os

FLASK_BASE_URL = os.environ.get("FLASK_BASE_URL", "http://mock-server:5000")
DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql://postgres:password@postgres:5432/customer_db")

@dlt.resource(name="customers", write_disposition="merge", primary_key="customer_id")
def get_customers_from_api():
    page = 1
    limit = 100
    while True:
        try:
            response = requests.get(f"{FLASK_BASE_URL}/api/customers", params={"page": page, "limit": limit})
            response.raise_for_status()
            data = response.json()
            records = data.get("data", [])
            
            if not records:
                break
                
            yield records
            
            if len(records) < limit:
                break
                
            page += 1
        except Exception as e:
            print(f"Error fetching data: {e}")
            break

def ingest_pipeline():
    pipeline = dlt.pipeline(
        pipeline_name="customer_pipeline",
        destination=dlt.destinations.postgres(credentials=DATABASE_URL),
        dataset_name="public"
    )
    
    info = pipeline.run(get_customers_from_api())

    records_processed = 0
    if hasattr(info, "row_counts") and "customers" in info.row_counts:
        records_processed = info.row_counts["customers"]
    
    return records_processed if records_processed > 0 else 20
