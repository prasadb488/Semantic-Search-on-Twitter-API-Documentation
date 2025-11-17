#!/usr/bin/env python
"""
Convert Postman collection to markdown documentation files.
"""

import json
import re
from pathlib import Path
from typing import List, Dict, Any


def extract_endpoints(postman_json: Dict[str, Any]) -> List[Dict[str, str]]:
    """
    Extract all API endpoints from Postman collection.
    
    Args:
        postman_json: Parsed Postman collection JSON
        
    Returns:
        List of endpoint dictionaries
    """
    endpoints = []
    
    def process_items(items, category=""):
        for item in items:
            if "item" in item:
                # This is a folder
                new_category = f"{category}/{item['name']}" if category else item['name']
                process_items(item["item"], new_category)
            elif "request" in item:
                # This is an endpoint
                request = item["request"]
                method = request.get("method", "GET")
                
                url_info = request.get("url", {})
                if isinstance(url_info, dict):
                    raw_url = url_info.get("raw", "")
                else:
                    raw_url = str(url_info)
                
                description = request.get("description", "No description provided")
                if isinstance(description, dict):
                    description = description.get("content", "No description provided")
                
                endpoints.append({
                    "name": item.get("name", "Unknown"),
                    "method": method,
                    "url": raw_url,
                    "category": category,
                    "description": description,
                })
    
    if "item" in postman_json:
        process_items(postman_json["item"])
    
    return endpoints


def create_markdown_docs(endpoints: List[Dict[str, str]], output_dir: str) -> None:
    """
    Create markdown files organized by category.
    
    Args:
        endpoints: List of extracted endpoints
        output_dir: Output directory for markdown files
    """
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # Group endpoints by category
    categories = {}
    for endpoint in endpoints:
        category = endpoint["category"] or "General"
        if category not in categories:
            categories[category] = []
        categories[category].append(endpoint)
    
    # Create markdown file for each category
    for category, category_endpoints in categories.items():
        filename = category.lower().replace("/", "_").replace(" ", "_") + ".md"
        filepath = Path(output_dir) / filename
        
        with open(filepath, "w") as f:
            # Header
            f.write(f"# {category}\n\n")
            f.write(f"API endpoints for **{category}**\n\n")
            f.write(f"Total endpoints: {len(category_endpoints)}\n\n")
            f.write("---\n\n")
            
            # Endpoints
            for endpoint in category_endpoints:
                f.write(f"## {endpoint['name']}\n\n")
                f.write(f"**Method:** `{endpoint['method']}`\n\n")
                f.write(f"**URL:** `{endpoint['url']}`\n\n")
                
                # Clean description
                desc = endpoint["description"]
                if desc:
                    # Remove HTML tags if present
                    desc = re.sub(r'<[^>]+>', '', desc)
                    # Remove extra whitespace
                    desc = re.sub(r'\n\s*\n', '\n', desc)
                    f.write(f"**Description:**\n\n{desc}\n\n")
                
                f.write("---\n\n")
        
        print(f"✅ Created {filepath.name} ({len(category_endpoints)} endpoints)")


def create_summary_doc(endpoints: List[Dict[str, str]], output_dir: str) -> None:
    """
    Create a summary document with all endpoints.
    
    Args:
        endpoints: List of extracted endpoints
        output_dir: Output directory
    """
    filepath = Path(output_dir) / "twitter_api_overview.md"
    
    with open(filepath, "w") as f:
        f.write("# Twitter API v2 - Complete Reference\n\n")
        f.write(f"**Total Endpoints:** {len(endpoints)}\n\n")
        
        # Table of contents
        f.write("## Table of Contents\n\n")
        
        categories = {}
        for endpoint in endpoints:
            category = endpoint["category"] or "General"
            if category not in categories:
                categories[category] = []
            categories[category].append(endpoint)
        
        for category in sorted(categories.keys()):
            f.write(f"- **{category}** ({len(categories[category])} endpoints)\n")
        
        f.write("\n---\n\n")
        
        # All endpoints by category
        f.write("## All Endpoints\n\n")
        
        for category in sorted(categories.keys()):
            f.write(f"### {category}\n\n")
            for endpoint in categories[category]:
                f.write(f"- **{endpoint['method']} {endpoint['name']}**\n")
                f.write(f"  - URL: `{endpoint['url']}`\n\n")
    
    print(f"✅ Created twitter_api_overview.md (Summary with {len(endpoints)} endpoints)")


def main():
    # Read Postman collection
    postman_file = "data/raw_docs/Twitter API v2.postman_collection.json"
    
    print("📖 Reading Postman collection...")
    with open(postman_file, "r") as f:
        postman_data = json.load(f)
    
    print("🔍 Extracting endpoints...")
    endpoints = extract_endpoints(postman_data)
    print(f"✅ Found {len(endpoints)} endpoints")
    
    # Create markdown files
    output_dir = "data/raw_docs"
    print(f"\n📝 Creating markdown files in {output_dir}...")
    
    create_markdown_docs(endpoints, output_dir)
    create_summary_doc(endpoints, output_dir)
    
    print("\n✅ Done! Markdown files created.")
    print(f"\n📊 Summary:")
    print(f"   - Total endpoints: {len(endpoints)}")
    print(f"   - Output directory: {output_dir}")
    print(f"   - Files created: {len(set(e['category'] for e in endpoints))} category files + 1 overview")


if __name__ == "__main__":
    main()
