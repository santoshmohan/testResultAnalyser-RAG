from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document
import os
import pandas as pd
import logging
import argparse
import shutil

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')

CSV_PATH = "automation-results-random.csv"
parser = argparse.ArgumentParser(description='Populate Chroma vector DB from CSV')
parser.add_argument('--force', action='store_true', help='Delete existing DB and re-create')
parser.add_argument('--upsert', action='store_true', help='Add documents even if DB exists (may duplicate)')
args = parser.parse_args()

df = pd.read_csv(CSV_PATH)
embeddings = OllamaEmbeddings(model="mxbai-embed-large")

db_location = "./chrome_langchain_db"
# Default: add_documents only when DB does not exist
add_documents = not os.path.exists(db_location)

if args.force:
    if os.path.exists(db_location):
        logging.info("--force provided: removing existing DB at %s", db_location)
        shutil.rmtree(db_location)
    add_documents = True
elif args.upsert:
    logging.info("--upsert provided: will attempt to add documents even if DB exists")
    add_documents = True

logging.info(f"CSV path: %s", CSV_PATH)
logging.info("Dataframe shape: %s", df.shape)
logging.info("Dataframe columns: %s", list(df.columns))
logging.info("Persist directory: %s (add_documents=%s)", db_location, add_documents)

# Count failed tests based on CSV column `test_status`
if 'test_status' in df.columns:
    failed_df = df[df['test_status'].astype(str).str.upper() == 'FAIL']
    logging.info("Found %d failed tests (test_status=='FAIL')", len(failed_df))
else:
    failed_df = pd.DataFrame()
    logging.warning("Column 'test_status' not found in CSV; no failure counts available")

if add_documents:
    documents = []
    ids = []
    for i, row in df.iterrows():
        suite = str(row.get('test_suite', ''))
        name = str(row.get('test_name', ''))
        status = str(row.get('test_status', ''))
        error = str(row.get('error_message', ''))

        page_content = " ".join([suite, name, status, error]).strip()

        # Use full row dict as metadata so we can inspect entries later
        metadata = {k: (None if pd.isna(v) else v) for k, v in row.to_dict().items()}

        doc_id = str(i)
        logging.info("Creating document id=%s test_id=%s status=%s", doc_id, metadata.get('test_id'), metadata.get('test_status'))

        document = Document(
            page_content=page_content,
            metadata=metadata,
            id=doc_id
        )
        ids.append(doc_id)
        documents.append(document)

    logging.info("Adding %d documents to Chroma collection", len(documents))

    vector_store = Chroma(
        collection_name="testcase_results",
        persist_directory=db_location,
        embedding_function=embeddings
    )

    try:
        vector_store.add_documents(documents=documents, ids=ids)
        logging.info("Documents added and persisted to %s", db_location)
    except Exception as e:
        logging.exception("Failed to add documents to vector store: %s", e)
else:
    logging.info("Skipping adding documents because persist directory exists")
    vector_store = Chroma(
        collection_name="testcase_results",
        persist_directory=db_location,
        embedding_function=embeddings
    )

retriever = vector_store.as_retriever(
    search_kwargs={"k": 5}
)