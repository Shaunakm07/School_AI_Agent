import os
import chromadb
from chromadb.config import Settings
import PyPDF2
from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List, Dict, Any
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BiologyVectorDB:
    """
    A vector database class for storing and retrieving biology exam papers.
    Uses ChromaDB for vector storage and sentence-transformers for embeddings.
    """
    
    def __init__(self, data_dir: str = "data/biology", persist_directory: str = "chroma_db"):
        """
        Initialize the vector database.
        
        Args:
            data_dir: Directory containing PDF files
            persist_directory: Directory to persist ChromaDB data
        """
        self.data_dir = Path(data_dir)
        self.persist_directory = persist_directory
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Initialize sentence transformer model
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name="biology_papers",
            metadata={"description": "Biology exam papers and study materials"}
        )
        
        logger.info(f"Vector database initialized. Collection: {self.collection.name}")
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """
        Extract text content from a PDF file.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Extracted text content
        """
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                
                for page_num in range(len(pdf_reader.pages)):
                    page = pdf_reader.pages[page_num]
                    text += page.extract_text() + "\n"
                
                return text.strip()
        except Exception as e:
            logger.error(f"Error extracting text from {pdf_path}: {str(e)}")
            return ""
    
    def chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """
        Split text into overlapping chunks for better vector representation.
        
        Args:
            text: Input text to chunk
            chunk_size: Maximum size of each chunk
            overlap: Number of characters to overlap between chunks
            
        Returns:
            List of text chunks
        """
        if len(text) <= chunk_size:
            return [text]
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            
            # Try to break at sentence boundary
            if end < len(text):
                # Look for sentence endings within the last 100 characters
                sentence_end = text.rfind('.', start, end)
                if sentence_end > start + chunk_size - 100:
                    end = sentence_end + 1
            
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            start = end - overlap
            if start >= len(text):
                break
        
        return chunks
    
    def process_pdf_file(self, pdf_path: str) -> List[Dict[str, Any]]:
        """
        Process a single PDF file and return document chunks with metadata.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            List of document chunks with metadata
        """
        pdf_path = Path(pdf_path)
        text = self.extract_text_from_pdf(str(pdf_path))
        
        if not text:
            logger.warning(f"No text extracted from {pdf_path}")
            return []
        
        # Extract metadata from filename
        filename = pdf_path.stem
        year = None
        level = "unknown"
        
        # Parse filename for year and level
        if "higher" in filename.lower():
            level = "higher"
            year = filename.split("_")[-1] if "_" in filename else None
        elif "ordinary" in filename.lower():
            level = "ordinary"
            year = filename.split("_")[-1] if "_" in filename else None
        else:
            # For files like biology_2007.pdf
            parts = filename.split("_")
            if len(parts) >= 2 and parts[-1].isdigit():
                year = parts[-1]
                level = "general"
        
        # Chunk the text
        chunks = self.chunk_text(text)
        
        # Create document chunks with metadata
        documents = []
        for i, chunk in enumerate(chunks):
            doc_id = f"{filename}_chunk_{i}"
            metadata = {
                "filename": filename,
                "year": year,
                "level": level,
                "chunk_index": i,
                "total_chunks": len(chunks),
                "file_path": str(pdf_path)
            }
            
            documents.append({
                "id": doc_id,
                "text": chunk,
                "metadata": metadata
            })
        
        logger.info(f"Processed {pdf_path}: {len(chunks)} chunks created")
        return documents
    
    def add_documents_to_collection(self, documents: List[Dict[str, Any]]) -> None:
        """
        Add documents to the ChromaDB collection.
        
        Args:
            documents: List of document dictionaries
        """
        if not documents:
            return
        
        # Extract data for ChromaDB
        ids = [doc["id"] for doc in documents]
        texts = [doc["text"] for doc in documents]
        metadatas = [doc["metadata"] for doc in documents]
        
        # Generate embeddings
        embeddings = self.model.encode(texts).tolist()
        
        # Add to collection
        self.collection.add(
            ids=ids,
            documents=texts,
            metadatas=metadatas,
            embeddings=embeddings
        )
        
        logger.info(f"Added {len(documents)} documents to collection")
    
    def process_all_pdfs(self) -> None:
        """
        Process all PDF files in the data directory and add them to the vector database.
        """
        if not self.data_dir.exists():
            logger.error(f"Data directory {self.data_dir} does not exist")
            return
        
        pdf_files = list(self.data_dir.glob("*.pdf"))
        
        if not pdf_files:
            logger.warning(f"No PDF files found in {self.data_dir}")
            return
        
        logger.info(f"Found {len(pdf_files)} PDF files to process")
        
        total_documents = 0
        for pdf_file in pdf_files:
            logger.info(f"Processing {pdf_file.name}...")
            documents = self.process_pdf_file(pdf_file)
            
            if documents:
                self.add_documents_to_collection(documents)
                total_documents += len(documents)
        
        logger.info(f"Processing complete. Total documents added: {total_documents}")
    
    def search(self, query: str, n_results: int = 5, filter_metadata: Dict = None) -> List[Dict[str, Any]]:
        """
        Search for similar documents in the vector database.
        
        Args:
            query: Search query
            n_results: Number of results to return
            filter_metadata: Optional metadata filters
            
        Returns:
            List of search results with documents and metadata
        """
        # Generate query embedding
        query_embedding = self.model.encode([query]).tolist()[0]
        
        # Search in collection
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=filter_metadata
        )
        
        # Format results
        formatted_results = []
        for i in range(len(results['ids'][0])):
            formatted_results.append({
                "id": results['ids'][0][i],
                "text": results['documents'][0][i],
                "metadata": results['metadatas'][0][i],
                "distance": results['distances'][0][i]
            })
        
        return formatted_results
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the collection.
        
        Returns:
            Dictionary with collection statistics
        """
        count = self.collection.count()
        
        # Get sample of documents to analyze metadata
        sample_results = self.collection.get(limit=min(100, count))
        
        years = set()
        levels = set()
        
        if sample_results['metadatas']:
            for metadata in sample_results['metadatas']:
                if metadata.get('year'):
                    years.add(metadata['year'])
                if metadata.get('level'):
                    levels.add(metadata['level'])
        
        return {
            "total_documents": count,
            "years_covered": sorted(list(years)),
            "levels_covered": sorted(list(levels)),
            "collection_name": self.collection.name
        }
    
    def reset_collection(self) -> None:
        """
        Reset the collection (delete all documents).
        """
        self.client.delete_collection("biology_papers")
        self.collection = self.client.create_collection(
            name="biology_papers",
            metadata={"description": "Biology exam papers and study materials"}
        )
        logger.info("Collection reset successfully")

# Global instance
vector_db = None

def initialize_vector_db(data_dir: str = "data/biology", persist_directory: str = "chroma_db") -> BiologyVectorDB:
    """
    Initialize the global vector database instance.
    
    Args:
        data_dir: Directory containing PDF files
        persist_directory: Directory to persist ChromaDB data
        
    Returns:
        Initialized BiologyVectorDB instance
    """
    global vector_db
    if vector_db is None:
        vector_db = BiologyVectorDB(data_dir, persist_directory)
    return vector_db

def get_vector_db() -> BiologyVectorDB:
    """
    Get the global vector database instance.
    
    Returns:
        BiologyVectorDB instance
    """
    global vector_db
    if vector_db is None:
        raise RuntimeError("Vector database not initialized. Call initialize_vector_db() first.")
    return vector_db
