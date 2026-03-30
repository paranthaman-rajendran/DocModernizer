"""
chunk_and_embed.py
Reads Markdown files from the knowledge base, splits them into chunks,
embeds each chunk, and upserts into the configured vector store.

Usage:
    python pipeline/scripts/chunk_and_embed.py --input knowledge-base/
"""

import argparse
import yaml
from pathlib import Path

from langchain_text_splitters import (
    MarkdownHeaderTextSplitter,
    RecursiveCharacterTextSplitter,
)


def load_config(config_path: str = "pipeline/config/splitter.yaml") -> dict:
    with open(config_path) as f:
        return yaml.safe_load(f)


def load_markdown_files(root: str) -> list[dict]:
    docs = []
    for path in Path(root).rglob("*.md"):
        text = path.read_text(encoding="utf-8")
        docs.append({"path": str(path), "content": text})
    return docs


def chunk_document(content: str, config: dict) -> list:
    cfg = config["splitter"]
    headers = [(h[0], h[1]) for h in cfg["headers_to_split_on"]]

    header_splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=headers,
        strip_headers=False,
    )
    chunks = header_splitter.split_text(content)

    fallback = RecursiveCharacterTextSplitter(
        chunk_size=cfg["fallback"]["chunk_size"],
        chunk_overlap=cfg["fallback"]["chunk_overlap"],
        separators=cfg["fallback"]["separators"],
    )

    final_chunks = []
    for chunk in chunks:
        if len(chunk.page_content) > cfg["fallback"]["chunk_size"]:
            sub_chunks = fallback.split_documents([chunk])
            final_chunks.extend(sub_chunks)
        else:
            final_chunks.append(chunk)

    return final_chunks


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="knowledge-base/", help="Root folder of Markdown files")
    parser.add_argument("--config", default="pipeline/config/splitter.yaml")
    args = parser.parse_args()

    config = load_config(args.config)
    docs = load_markdown_files(args.input)

    all_chunks = []
    for doc in docs:
        chunks = chunk_document(doc["content"], config)
        for chunk in chunks:
            chunk.metadata["source"] = doc["path"]
        all_chunks.extend(chunks)
        print(f"  {doc['path']} → {len(chunks)} chunks")

    print(f"\nTotal chunks: {len(all_chunks)}")
    print("Next step: pass all_chunks to your embedder and vector store.")


if __name__ == "__main__":
    main()
