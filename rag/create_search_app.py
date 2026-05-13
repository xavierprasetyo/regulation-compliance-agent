import os
import uuid
import time
from google.cloud import discoveryengine_v1 as discoveryengine
from google.api_core.client_options import ClientOptions
from google.api_core import exceptions
import google.auth

def create_data_store(project_id, location, datastore_id):
    client_options_dict = {"quota_project_id": project_id}
    if location != "global":
        client_options_dict["api_endpoint"] = f"{location}-discoveryengine.googleapis.com"
    client_options = ClientOptions(**client_options_dict)
    client = discoveryengine.DataStoreServiceClient(client_options=client_options)
    
    parent = client.collection_path(project_id, location, "default_collection")
    
    data_store = discoveryengine.DataStore(
        display_name="Legal and Regulatory Documents",
        industry_vertical=discoveryengine.IndustryVertical.GENERIC,
        content_config=discoveryengine.DataStore.ContentConfig.CONTENT_REQUIRED,
        solution_types=[discoveryengine.SolutionType.SOLUTION_TYPE_SEARCH]
    )
    
    request = discoveryengine.CreateDataStoreRequest(
        parent=parent,
        data_store_id=datastore_id,
        data_store=data_store
    )
    
    print(f"Creating Data Store (this takes a few minutes): {datastore_id}...")
    try:
        operation = client.create_data_store(request=request)
        response = operation.result()
        print(f"Data Store created: {response.name}")
        return response
    except exceptions.AlreadyExists:
        print(f"Data Store {datastore_id} already exists.")
        return client.get_data_store(name=client.data_store_path(project_id, location, datastore_id))

def create_search_engine(project_id, location, datastore_id, engine_id):
    client_options_dict = {"quota_project_id": project_id}
    if location != "global":
        client_options_dict["api_endpoint"] = f"{location}-discoveryengine.googleapis.com"
    client_options = ClientOptions(**client_options_dict)
    client = discoveryengine.EngineServiceClient(client_options=client_options)
    
    parent = client.collection_path(project_id, location, "default_collection")
    
    engine = discoveryengine.Engine(
        display_name="Legal Search App",
        data_store_ids=[datastore_id],
        solution_type=discoveryengine.SolutionType.SOLUTION_TYPE_SEARCH,
        search_engine_config=discoveryengine.Engine.SearchEngineConfig(
            search_tier=discoveryengine.SearchTier.SEARCH_TIER_ENTERPRISE,
            search_add_ons=[discoveryengine.SearchAddOn.SEARCH_ADD_ON_LLM]
        )
    )
    
    request = discoveryengine.CreateEngineRequest(
        parent=parent,
        engine_id=engine_id,
        engine=engine
    )
    
    print(f"Creating Search Engine (this takes a few minutes): {engine_id}...")
    try:
        operation = client.create_engine(request=request)
        response = operation.result()
        print(f"Search Engine created: {response.name}")
        return response
    except exceptions.AlreadyExists:
        print(f"Search Engine {engine_id} already exists.")
        return client.get_engine(name=client.engine_path(project_id, location, "default_collection", engine_id))

def import_documents_from_gcs(project_id, location, datastore_id, gcs_uris):
    client_options_dict = {"quota_project_id": project_id}
    if location != "global":
        client_options_dict["api_endpoint"] = f"{location}-discoveryengine.googleapis.com"
    client_options = ClientOptions(**client_options_dict)
    client = discoveryengine.DocumentServiceClient(client_options=client_options)
    
    parent = client.branch_path(project_id, location, datastore_id, "default_branch")
    
    request = discoveryengine.ImportDocumentsRequest(
        parent=parent,
        gcs_source=discoveryengine.GcsSource(
            input_uris=gcs_uris,
            data_schema="custom"
        ),
        reconciliation_mode=discoveryengine.ImportDocumentsRequest.ReconciliationMode.INCREMENTAL
    )
    
    print(f"Importing documents from {gcs_uris} into datastore {datastore_id}...")
    operation = client.import_documents(request=request)
    print("Waiting for import operation to complete (this may take a few minutes)...")
    response = operation.result()
    print(" Import completed.")
    return response

def main():
    # Attempt to get project ID from default credentials
    credentials, project_id = google.auth.default()
    if not project_id:
        print("Could not determine project ID. Please set GOOGLE_CLOUD_PROJECT environment variable.")
        return
        
    discovery_engine_location = os.environ.get("GOOGLE_CLOUD_LOCATION", "global")
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    bucket_file = os.path.join(script_dir, "bucket.txt")
    
    if not os.path.exists(bucket_file):
        print(f"File {bucket_file} not found. Please run upload_docs.py first.")
        return
        
    with open(bucket_file, "r") as f:
        bucket_name = f.read().strip()
        
    uid = uuid.uuid4().hex[:6]
    datastore_id = f"legal-docs-{uid}"
    engine_id = f"legal-search-{uid}"
    
    # 1. Create Data Store
    create_data_store(project_id, discovery_engine_location, datastore_id)
    
    # 2. Create Search Engine
    create_search_engine(project_id, discovery_engine_location, datastore_id, engine_id)
    
    # 3. Import files
    gcs_uris = [f"gs://{bucket_name}/*"]
    import_documents_from_gcs(project_id, discovery_engine_location, datastore_id, gcs_uris)
    
    # 4. Write out.txt
    out_file = os.path.join(script_dir, "out.txt")
    with open(out_file, "w") as f:
        f.write(f"PROJECT_ID={project_id}\n")
        f.write(f"LOCATION={discovery_engine_location}\n")
        f.write(f"DATASTORE_ID={datastore_id}\n")
        f.write(f"SEARCH_ENGINE_ID={engine_id}\n")
        
    print(f"Successfully finished initialization. Details written to {out_file}")

if __name__ == "__main__":
    main()
