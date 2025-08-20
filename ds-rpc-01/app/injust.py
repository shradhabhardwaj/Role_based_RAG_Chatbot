# app/injust.py (Hardened Version)

import os
import pandas as pd
import pypdf
from dataclasses import dataclass, field
from typing import List, Dict, Any
from collections import Counter


#imports for vectorisation
from langchain.text_splitter import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient, models

# --- Configuration ---
@dataclass
class Document:
    content: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    def __repr__(self):
        source = self.metadata.get('source', 'N/A')
        #roles = self.metadata.get('allowed_roles', [])
        #return f"Document(content='{self.content[:50].strip()}...', source='{source}', roles={roles})"
        return f"Document(content='{self.content[:50].strip()}...', metadata={self.metadata})"
    
ALL_ROLES = ["C-Level", "Finance", "HR", "Marketing", "Engineering", "Employee"]
ROLE_MAPPING = { "c_level": ["C-Level"], "finance": ["C-Level", "Finance"], "hr": ["C-Level", "HR"], "marketing": ["C-Level", "Marketing", "Finance"], "engineering": ["C-Level", "Engineering"], "general": ALL_ROLES }
DEFAULT_ROLES = ["C-Level"]

# --- File Loaders (with better error handling) ---
def load_pdf(file_path: str) -> List[Document]:
    try:
        reader = pypdf.PdfReader(file_path)
        documents = []
        for page_num, page in enumerate(reader.pages):
            content = page.extract_text()
            if content and not content.isspace():
                documents.append(Document(content=content, metadata={"source": file_path, "page_number": page_num + 1}))
            else:
                print(f"    [WARN] Page {page_num + 1} of '{file_path}' has no extractable text.")
        return documents
    except Exception as e:
        print(f"    [ERROR] Failed to load PDF {file_path}: {e}"); return []

def load_csv(file_path: str) -> List[Document]:
    try:
        df = pd.read_csv(file_path, encoding='utf-8', on_bad_lines='skip')
        documents = []
        for index, row in df.iterrows():
            content = ", ".join([f"{col}: {val}" for col, val in row.astype(str).items()])
            documents.append(Document(content=f"Row {index + 1}: {content}", metadata={"source": file_path, "row_number": index + 1}))
        return documents
    except Exception as e:
        print(f"    [ERROR] Failed to load CSV {file_path}: {e}"); return []

def load_text(file_path: str) -> List[Document]:
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return [Document(content=f.read(), metadata={"source": file_path})]
    except Exception as e:
        print(f"    [ERROR] Failed to load text file {file_path}: {e}"); return []

# --- Main Orchestrator (with heavy logging) ---
def load_and_process_documents(data_path: str) -> List[Document]:
    all_processed_documents = []
    
    print(f"\n[DEBUG] Attempting to walk directory: '{data_path}'")
    if not os.path.isdir(data_path):
        print(f"[ERROR] The directory does not exist. Please check the path.")
        return []

    # THIS IS THE CRUCIAL DEBUGGING PART
    if not any(os.walk(data_path)):
        print(f"[ERROR] os.walk() found nothing in '{data_path}'. Is the folder empty or are there permissions issues?")

    for root, dirs, files in os.walk(data_path):
        print(f"\n[DEBUG] Walking into -> ROOT: {root}")
        print(f"[DEBUG] Found Dirs: {dirs}")
        print(f"[DEBUG] Found Files: {files}")
        
        for file_name in files:
            file_path = os.path.join(root, file_name)
            try:
                parent_folder = os.path.basename(root).lower()
                allowed_roles = ROLE_MAPPING.get(parent_folder, DEFAULT_ROLES)
                print(f"  [INFO] Processing '{file_name}' with roles {allowed_roles}")
            except Exception as e:
                print(f"  [ERROR] Could not determine roles for {file_path}: {e}"); continue
            
            ext = os.path.splitext(file_name)[1].lower()
            loaded_docs = []
            if ext == '.pdf': loaded_docs = load_pdf(file_path)
            elif ext == '.csv': loaded_docs = load_csv(file_path)
            elif ext in ['.txt', '.md']: loaded_docs = load_text(file_path)
            else: print(f"  [WARN] Skipping unsupported file type: {file_name}"); continue
            
            for doc in loaded_docs: doc.metadata['allowed_roles'] = allowed_roles
            all_processed_documents.extend(loaded_docs)
    
    print(f"\n[SUCCESS] Finished processing. Total documents/chunks created: {len(all_processed_documents)}")
    return all_processed_documents

#---Chunking and vectorization---
def chunk_documents(documents:List[Document]) -> List[Document]:
    print("\n---Chuking documents----")
    text_splitter=RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200, length_function=len)
    all_chunks=[]
    for doc in documents:
        if doc.metadata.get("row_number") is None:
            chunks=text_splitter.split_text(doc.content)
            for i, chunk_content in enumerate(chunks):
                all_chunks.append(Document(content=chunk_content,metadata={**doc.metadata, "chunk_number":i+1}))
            else:
                all_chunks.append(doc)
    print(f"Total documents chunked into {len(all_chunks)} pieces.")
    return all_chunks

def get_qdrant_client() -> QdrantClient:
    # *** CRITICAL CHANGE HERE ***
    # The logs showed the gRPC API (for Python) is on port 6333.
    return QdrantClient("localhost", port=6333)

def vectorize_and_store(documents: List[Document], collection_name: str):
    """Vectorizes documents and stores them in Qdrant."""
    print("\n--- Phase 2: Vectorizing and Storing in Qdrant ---")
    client = get_qdrant_client()
    model = SentenceTransformer('all-MiniLM-L6-v2')
    vector_size = model.get_sentence_embedding_dimension()

    # Create or recreate the collection
    print(f"\n--- Setting up Qdrant Collection '{collection_name}' ---")
    client.recreate_collection(
        collection_name=collection_name,
        vectors_config=models.VectorParams(size=vector_size, distance=models.Distance.COSINE),
    )
    # Create a payload index for our RBAC filter
    client.create_payload_index(collection_name=collection_name, field_name="metadata.allowed_roles", field_schema=models.PayloadSchemaType.KEYWORD)
    print("Collection created successfully.")

     # Prepare and upsert points
    points_to_upsert = [
        models.PointStruct(
            id=i,
            vector=model.encode(doc.content).tolist(),
            payload={"metadata": doc.metadata, "content": doc.content}
        )
        for i, doc in enumerate(documents)
    ]
    client.upsert(collection_name=collection_name, points=points_to_upsert, wait=True)
    print(f"Successfully upserted {len(documents)} documents into Qdrant.")



# --- Execution Block (Using the confirmed correct pathing logic) ---
if __name__ == "__main__":

    #define constant
    DATA_DIR="resources/data"
    QDRANT_COLLECTION_NAME="finsolve_docs"

    #Robust pathing logic
    SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
    PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
    data_folder_path = os.path.join(PROJECT_ROOT, "resources", "data")
    
    #---Full Ingestion Pipeline---
    print(f"--- Starting Ingestion ---")
    print(f"Project Root determined as: {PROJECT_ROOT}")
    print(f"Data folder path constructed as: {data_folder_path}")
    
    processed_documents = load_and_process_documents(data_folder_path)
    
    """if processed_documents:
        print("\n--- Verification Summary ---")
        role_counts = Counter()
        for doc in processed_documents: role_counts.update(doc.metadata.get('allowed_roles', []))
        for role, count in role_counts.most_common(): 
            print(f"  - {role}: {count} document(s)")"""
    
    print(f"\n--- Phase 1 COMPLETE ---")
    print(f"Loaded {len(processed_documents)} initial documents from files.")

    # Phase 2, Step 1: Chunk documents
    chunked_docs = chunk_documents(processed_documents)

    # Phase 2, Step 2: Vectorize and store in Qdrant
    vectorize_and_store(chunked_docs, QDRANT_COLLECTION_NAME)

    print("\n--- Ingestion Pipeline Finished Successfully ---")