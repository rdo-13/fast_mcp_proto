# doc_server.py
from fastmcp import FastMCP
import os
import json
from pathlib import Path
from datetime import datetime

DOCS_DIR = os.path.join(os.path.expanduser("~"), "test-docs")

mcp = FastMCP("Document Brain")

# ──────────────────────────────
# TOOLS - actions the model can take
# ──────────────────────────────

@mcp.tool
def list_documents() -> str:
    """List all documents in the docs directory with metadata"""
    files = []
    for f in Path(DOCS_DIR).rglob("*.*"):
        stat = f.stat()
        files.append({
            "name": f.name,
            "path": str(f.relative_to(DOCS_DIR)),
            "size_kb": round(stat.st_size / 1024, 2),
            "modified": datetime.fromtimestamp(stat.st_mtime).isoformat()
        })
    return json.dumps(files, indent=2)

@mcp.tool
def read_document(filename: str) -> str:
    """Read the full content of a document by filename"""
    filepath = Path(DOCS_DIR) / filename
    if not filepath.exists():
        return f"Error: '{filename}' not found"
    return filepath.read_text(encoding="utf-8")

@mcp.tool
def search_documents(query: str) -> str:
    """Search all documents for a keyword or phrase"""
    results = []
    for f in Path(DOCS_DIR).rglob("*.md"):
        content = f.read_text(encoding="utf-8")
        if query.lower() in content.lower():
            lines = [
                line.strip() for line in content.split("\n")
                if query.lower() in line.lower()
            ]
            results.append({
                "file": f.name,
                "matching_lines": lines
            })
    return json.dumps(results, indent=2) if results else "No matches found"

@mcp.tool
def read_all_documents() -> str:
    """Read and return all documents concatenated with headers"""
    output = []
    for f in sorted(Path(DOCS_DIR).rglob("*.md")):
        content = f.read_text(encoding="utf-8")
        output.append(f"=== {f.name} ===\n{content}")
    return "\n\n".join(output)

@mcp.tool
def create_document(filename: str, content: str) -> str:
    """Create a new document in the docs directory"""
    filepath = Path(DOCS_DIR) / filename
    filepath.write_text(content, encoding="utf-8")
    return f"Created: {filepath}"

# ──────────────────────────────
# RESOURCES - data the model can read
# ──────────────────────────────

@mcp.resource("docs://index")
def docs_index() -> str:
    """Index of all available documents"""
    files = [f.name for f in Path(DOCS_DIR).rglob("*.md")]
    return json.dumps(files)

@mcp.resource("docs://{filename}")
def doc_content(filename: str) -> str:
    """Content of a specific document"""
    filepath = Path(DOCS_DIR) / filename
    if filepath.exists():
        return filepath.read_text(encoding="utf-8")
    return f"Document '{filename}' not found"

# ──────────────────────────────
# PROMPTS - reusable prompt templates
# ──────────────────────────────

@mcp.prompt
def summarize_project() -> str:
    """Summarize all project documentation"""
    return """Read all documents using the read_all_documents tool.
    Provide a concise project summary covering:
    1. Project goals and requirements
    2. Technical architecture decisions
    3. Recent meeting outcomes
    4. Overall project status"""

@mcp.prompt
def find_gaps() -> str:
    """Find inconsistencies across project docs"""
    return """Read all documents using the read_all_documents tool.
    Cross-reference them and identify:
    - Requirements not covered in architecture
    - Architecture decisions not in meeting notes
    - Any contradictions between documents
    Present as a prioritized list with severity ratings."""

@mcp.prompt
def generate_standup() -> str:
    """Generate a standup update from project docs"""
    return """Read all documents using the read_all_documents tool.
    Generate a standup update with:
    - Yesterday: what's been documented/decided
    - Today: suggested next steps based on gaps
    - Blockers: unresolved or missing items
    Keep it concise, 2-3 bullets per section, first person."""

if __name__ == "__main__":
    mcp.run()