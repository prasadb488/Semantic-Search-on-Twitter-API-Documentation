# 🔍 Semantic Search for Twitter API Documentation

A CLI tool that uses semantic search to find relevant information in Twitter API documentation using embeddings and FAISS vector indexing.

## 📋 Features

- 📄 **Document Chunking**: Splits markdown files into manageable chunks
- 🧠 **Embeddings**: Generates embeddings using SentenceTransformer or OpenAI
- 🗂️ **FAISS Indexing**: Fast similarity search with FAISS vector index
- 🔎 **Semantic Search**: Find relevant docs by natural language queries
- 💾 **Persistence**: Save and load embeddings for quick searches

## 🚀 Quick Start

### 1. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # Mac/Linux
# venv\Scripts\activate  # Windows
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Download Docs

Place your Twitter API documentation (markdown files) in `data/raw_docs/`

### 4. Run Semantic Search

```bash
python semantic_search.py --query "how to fetch tweets"
```

## 📁 Project Structure

```
semantic-search-twitter/
├── data/
│   └── raw_docs/           # Twitter API docs (markdown)
├── embeddings/
│   ├── index.faiss         # Vector index
│   └── metadata.json       # Chunk metadata
├── src/
│   ├── chunker.py          # Document chunking
│   ├── embedder.py         # Embedding generation
│   ├── indexer.py          # FAISS indexing
│   ├── search.py           # Search implementation
│   └── utils.py            # Helper functions
├── semantic_search.py      # Main CLI script
├── requirements.txt        # Dependencies
└── README.md               # This file
```

## 🔧 Development

### Step-by-step Implementation:

1. ✅ Parse markdown files (`src/chunker.py`)
2. ✅ Generate embeddings (`src/embedder.py`)
3. ✅ Build vector index (`src/indexer.py`)
4. ✅ Implement search (`src/search.py`)
5. ✅ Create CLI (`semantic_search.py`)

## 📚 Configuration

Create a `.env` file for API keys (optional):

```
OPENAI_API_KEY=your_key_here
```

## 🤝 Contributing

Feel free to extend with more features!

## 📝 License

MIT
