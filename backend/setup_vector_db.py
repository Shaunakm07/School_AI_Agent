#!/usr/bin/env python3
"""
Script to initialize and populate the vector database with biology PDFs.
Run this script to set up the vector database for the first time.
"""

import os
import sys
from pathlib import Path

# Add the backend directory to the Python path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from vector_db import initialize_vector_db

def main():
    """Main function to set up the vector database."""
    print("🔬 Biology Vector Database Setup")
    print("=" * 40)
    
    # Check if data directory exists
    data_dir = "../data/biology"
    if not Path(data_dir).exists():
        print(f"❌ Error: Data directory '{data_dir}' not found!")
        print("Please ensure the biology PDF files are in the correct location.")
        return False
    
    # Count PDF files
    pdf_files = list(Path(data_dir).glob("*.pdf"))
    print(f"📁 Found {len(pdf_files)} PDF files in {data_dir}")
    
    if not pdf_files:
        print("❌ No PDF files found!")
        return False
    
    # List the files
    print("\n📄 PDF Files to process:")
    for pdf_file in sorted(pdf_files):
        print(f"  - {pdf_file.name}")
    
    # Initialize vector database
    print(f"\n🚀 Initializing vector database...")
    try:
        vector_db = initialize_vector_db(data_dir, "chroma_db")
        print("✅ Vector database initialized successfully!")
    except Exception as e:
        print(f"❌ Error initializing vector database: {str(e)}")
        return False
    
    # Process PDFs
    print(f"\n📚 Processing PDF files...")
    try:
        vector_db.process_all_pdfs()
        print("✅ PDFs processed successfully!")
    except Exception as e:
        print(f"❌ Error processing PDFs: {str(e)}")
        return False
    
    # Get statistics
    print(f"\n📊 Database Statistics:")
    try:
        stats = vector_db.get_collection_stats()
        print(f"  - Total documents: {stats['total_documents']}")
        print(f"  - Years covered: {', '.join(stats['years_covered'])}")
        print(f"  - Levels covered: {', '.join(stats['levels_covered'])}")
    except Exception as e:
        print(f"❌ Error getting statistics: {str(e)}")
        return False
    
    print(f"\n🎉 Vector database setup complete!")
    print(f"💾 Database stored in: chroma_db/")
    print(f"🌐 You can now use the API endpoints to search and chat with the biology content.")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
