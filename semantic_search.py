#!/usr/bin/env python
"""
CLI for semantic search on Twitter API documentation.

Usage:
    python semantic_search.py --query "how to fetch tweets"
    python semantic_search.py --index  # Build index from docs
"""

import argparse
import sys
from pathlib import Path

from src.utils import load_markdown_files, ensure_directory
from src.chunker import DocumentChunker
from src.search import SemanticSearch


def build_index(docs_dir: str = "data/raw_docs", 
                index_dir: str = "embeddings",
                model: str = "sentence-transformers/all-MiniLM-L6-v2") -> None:
    """
    Build semantic search index from documents.
    
    Args:
        docs_dir: Directory containing markdown docs
        index_dir: Directory to save index
        model: Embedding model to use
    """
    print("🚀 Building semantic search index...")
    
    # Load documents
    print(f"📄 Loading documents from {docs_dir}...")
    documents = load_markdown_files(docs_dir)
    
    if not documents:
        print(f"❌ No markdown files found in {docs_dir}")
        print(f"   Place your Twitter API docs (*.md) in this directory")
        return
    
    print(f"✅ Loaded {len(documents)} documents")
    
    # Chunk documents
    print("✂️  Chunking documents...")
    chunker = DocumentChunker(chunk_size=500, overlap=100)
    chunks = chunker.chunk_documents(documents)
    print(f"✅ Created {len(chunks)} chunks")
    
    # Create search engine and index
    print("🧠 Generating embeddings and building index...")
    search_engine = SemanticSearch(model)
    search_engine.index_chunks(chunks)
    
    # Save index
    ensure_directory(index_dir)
    index_path = f"{index_dir}/index.faiss"
    metadata_path = f"{index_dir}/metadata.json"
    search_engine.save_index(index_path, metadata_path)
    
    print("✅ Index built and saved!")
    print(f"   📊 Total chunks indexed: {len(chunks)}")
    print(f"   💾 Index saved to: {index_path}")


def search(query: str, 
          index_dir: str = "embeddings",
          model: str = "sentence-transformers/all-MiniLM-L6-v2",
          k: int = 5,
          output_format: str = "json") -> None:
    """
    Search the index for relevant documents.
    
    Args:
        query: Search query
        index_dir: Directory containing saved index
        model: Embedding model to use
        k: Number of results to return
        output_format: Output format ("text" or "json")
    """
    import json
    
    index_path = f"{index_dir}/index.faiss"
    metadata_path = f"{index_dir}/metadata.json"
    
    # Check if index exists
    if not Path(index_path).exists():
        print(f"❌ Index not found at {index_path}")
        print("   Run: python semantic_search.py --index")
        return
    
    if output_format != "json":
        print(f"🔍 Searching for: '{query}'")
    
    # Load and search
    search_engine = SemanticSearch(model)
    search_engine.load_index(index_path, metadata_path)
    
    results = search_engine.search(query, k=k)
    
    if not results:
        if output_format == "json":
            print(json.dumps({"status": "error", "message": "No results found", "results": []}, indent=2))
        else:
            print("❌ No results found")
        return
    
    # JSON output format
    if output_format == "json":
        output = {
            "status": "success",
            "query": query,
            "results_count": len(results),
            "results": [
                {
                    "rank": i + 1,
                    "source": result.get('source', 'Unknown'),
                    "chunk_id": result.get('chunk_id', None),
                    "similarity_score": round(result.get('similarity_score', 0), 4),
                    "char_count": result.get('char_count', 0),
                    "text": result.get('text', '')
                }
                for i, result in enumerate(results)
            ]
        }
        print(json.dumps(output, indent=2))
    else:
        # Text output format (original)
        print(f"\n✅ Found {len(results)} results:\n")
        print("=" * 80)
        
        for i, result in enumerate(results, 1):
            print(f"\n📌 Result {i}")
            print(f"   Source: {result.get('source', 'Unknown')}")
            print(f"   Chunk ID: {result.get('chunk_id', 'N/A')}")
            print(f"   Similarity: {result.get('similarity_score', 0):.2%}")
            print(f"   Text ({result.get('char_count', 0)} chars):")
            print(f"   {'-' * 76}")
            
            text = result.get('text', '')
            # Print first 300 chars, then ellipsis if longer
            if len(text) > 300:
                print(f"   {text[:300]}...")
            else:
                print(f"   {text}")
            print(f"   {'-' * 76}")


def main():
    parser = argparse.ArgumentParser(
        description="Semantic search for Twitter API documentation"
    )
    
    parser.add_argument(
        "--query",
        type=str,
        help="Search query"
    )
    parser.add_argument(
        "--index",
        action="store_true",
        help="Build index from documents in data/raw_docs/"
    )
    parser.add_argument(
        "--docs-dir",
        type=str,
        default="data/raw_docs",
        help="Directory containing markdown documents"
    )
    parser.add_argument(
        "--index-dir",
        type=str,
        default="embeddings",
        help="Directory to store/load index"
    )
    parser.add_argument(
        "--model",
        type=str,
        default="sentence-transformers/all-MiniLM-L6-v2",
        help="Embedding model to use"
    )
    parser.add_argument(
        "-k",
        type=int,
        default=5,
        help="Number of results to return"
    )
    parser.add_argument(
        "--text",
        action="store_true",
        dest="output_text",
        help="Output results as formatted text (default is JSON)"
    )
    
    args = parser.parse_args()
    
    if not args.query and not args.index:
        parser.print_help()
        return
    
    try:
        if args.index:
            build_index(args.docs_dir, args.index_dir, args.model)
        
        if args.query:
            output_format = "text" if args.output_text else "json"
            search(args.query, args.index_dir, args.model, args.k, output_format)
    
    except KeyboardInterrupt:
        print("\n⚠️  Interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
