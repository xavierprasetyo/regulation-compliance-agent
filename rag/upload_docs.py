import os
import uuid
from google.cloud import storage
import google.auth

def create_gcs_bucket(project_id, location):
    storage_client = storage.Client(project=project_id)
    # create a unique bucket name
    bucket_name = f"rag-docs-bucket-{uuid.uuid4().hex[:8]}"
    bucket = storage_client.bucket(bucket_name)
    bucket = storage_client.create_bucket(bucket, location=location)
    print(f"Created bucket {bucket.name} in {location}")
    return bucket

def upload_to_gcs(bucket, local_dir):
    print(f"Uploading files from {local_dir} to {bucket.name}...")
    for filename in os.listdir(local_dir):
        file_path = os.path.join(local_dir, filename)
        if os.path.isfile(file_path):
            blob = bucket.blob(filename)
            blob.upload_from_filename(file_path)
            print(f"Uploaded {filename}")

def main():
    # Attempt to get project ID from default credentials
    credentials, project_id = google.auth.default()
    if not project_id:
        print("Could not determine project ID. Please set GOOGLE_CLOUD_PROJECT environment variable.")
        return
        
    bucket_location = "US" 
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    sample_docs_dir = os.path.join(script_dir, "sample_docs")
    
    if not os.path.exists(sample_docs_dir):
        print(f"Directory {sample_docs_dir} not found. Please create it and add files.")
        return
        
    # 1. Create Bucket and Upload
    bucket = create_gcs_bucket(project_id, bucket_location)
    upload_to_gcs(bucket, sample_docs_dir)
    
    # 2. Write bucket.txt to pass info to the next script
    out_file = os.path.join(script_dir, "bucket.txt")
    with open(out_file, "w") as f:
        f.write(bucket.name)
        
    print(f"\nSuccessfully finished upload. Bucket name written to {out_file}")

if __name__ == "__main__":
    main()
