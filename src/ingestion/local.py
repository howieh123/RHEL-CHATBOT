import os
from typing import List
from llama_index.core import SimpleDirectoryReader, Document
import logging

logger = logging.getLogger(__name__)

def ingest_local_files(path: str) -> List[Document]:
    """
    Reads local PDF or text files from a directory or a single file path.
    
    Args:
        path: Path to a file or directory.
        
    Returns:
        List of LlamaIndex Document objects.
    """
    if not os.path.exists(path):
        logger.error(f"Path does not exist: {path}")
        return []
    
    try:
        # SimpleDirectoryReader handles both directories and single files
        # It automatically detects file types based on extensions
        reader = SimpleDirectoryReader(
            input_dir=path if os.path.isdir(path) else None,
            input_files=[path] if os.path.isfile(path) else None,
            required_exts=[".pdf", ".txt", ".md"],
            recursive=True
        )
        
        documents = reader.load_data()
        logger.info(f"Loaded {len(documents)} documents from {path}")
        return documents
    except Exception as e:
        logger.error(f"Error ingesting local files from {path}: {e}")
        return []
