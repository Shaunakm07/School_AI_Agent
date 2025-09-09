#!/usr/bin/env python3
"""
Test script for the vector database functionality.
This script tests search and retrieval capabilities.
"""

import os
import sys
from pathlib import Path

# Add the backend directory to the Python path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from vector_db import initialize_vector_db

def test_search_queries():
    """Test various search queries on the vector database."""
    print("🔍 Testing Vector Database Search")
    print("=" * 40)
    
    # Initialize vector database
    try:
        vector_db = initialize_vector_db("data/biology", "chroma_db")
        print("✅ Vector database loaded successfully!")
    except Exception as e:
        print(f"❌ Error loading vector database: {str(e)}")
        return False
    
    # Get collection stats
    stats = vector_db.get_collection_stats()
    print(f"📊 Database contains {stats['total_documents']} documents")
    
    # Test queries
    test_queries = [
        "What is photosynthesis?",
        "Explain the process of cell division",
        "What are the different types of blood cells?",
        "How does the nervous system work?",
        "What is DNA replication?",
        "Explain the carbon cycle",
        "What are enzymes and how do they work?",
        "Describe the structure of a plant cell"
    ]
    
    print(f"\n🔍 Testing {len(test_queries)} search queries...")
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n{i}. Query: '{query}'")
        try:
            results = vector_db.search(query, n_results=3)
            print(f"   Found {len(results)} relevant documents:")
            
            for j, result in enumerate(results, 1):
                metadata = result['metadata']
                filename = metadata.get('filename', 'Unknown')
                year = metadata.get('year', 'Unknown')
                level = metadata.get('level', 'Unknown')
                distance = result['distance']
                
                print(f"   {j}. {filename} (Year: {year}, Level: {level}, Similarity: {1-distance:.3f})")
                print(f"      Preview: {result['text'][:100]}...")
                
        except Exception as e:
            print(f"   ❌ Error searching: {str(e)}")
    
    print(f"\n✅ Search testing complete!")
    return True

def test_filtered_search():
    """Test filtered search by year and level."""
    print(f"\n🎯 Testing Filtered Search")
    print("=" * 40)
    
    try:
        vector_db = initialize_vector_db("data/biology", "chroma_db")
        
        # Test search by year
        print("Searching for documents from 2020...")
        results = vector_db.search("photosynthesis", n_results=3, filter_metadata={"year": "2020"})
        print(f"Found {len(results)} documents from 2020")
        
        # Test search by level
        print("\nSearching for higher level documents...")
        results = vector_db.search("cell division", n_results=3, filter_metadata={"level": "higher"})
        print(f"Found {len(results)} higher level documents")
        
        print("✅ Filtered search testing complete!")
        return True
        
    except Exception as e:
        print(f"❌ Error in filtered search: {str(e)}")
        return False

def main():
    """Main test function."""
    print("🧪 Vector Database Test Suite")
    print("=" * 50)
    
    # Check if database exists
    if not Path("chroma_db").exists():
        print("❌ Vector database not found!")
        print("Please run setup_vector_db.py first to create the database.")
        return False
    
    # Run tests
    success1 = test_search_queries()
    success2 = test_filtered_search()
    
    if success1 and success2:
        print(f"\n🎉 All tests passed!")
        return True
    else:
        print(f"\n❌ Some tests failed!")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
