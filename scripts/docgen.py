import argparse
import pathlib
import subprocess
import sys
import httpx

OLLAMA_URL = "http://localhost:11434/v1/chat/completions"
DOC_MODEL = "qwen2.5:3b"

SYSTEM_PROMPT = """You are a Principal AI Systems Architect writing technical study notes.
Given the code or git diff implemented for a specific build day, produce a clean Markdown document with:
1. **Core AI & Systems Mental Models** (underlying AI inference, distributed systems, or security concepts)
2. **Code-to-Architecture Mapping** (how specific classes/functions implement those concepts)
3. **Trade-offs & Failure Modes** (what breaks at scale and how this design prevents it)
4. **3 Principal Interview Questions & Concise Answers** based on today's work.
Keep explanations crisp, concrete, and grounded strictly in the provided code."""


def gather_context(file_paths: list[str], diff_only: bool) -> str:
    if diff_only:
        tracked = subprocess.run(
            ["git", "diff", "HEAD", "--", "*.py"], capture_output=True, text=True
        ).stdout
        untracked = subprocess.run(
            ["git", "ls-files", "--others", "--exclude-standard", "*.py"],
            capture_output=True,
            text=True,
        ).stdout.splitlines()
        new_files = "\n\n".join(
            f"### New File: `{f}`\n```python\n{pathlib.Path(f).read_text()}\n```"
            for f in untracked
            if pathlib.Path(f).exists()
        )
        return f"### Git Diff (Modified Files)\n```diff\n{tracked}\n```\n\n{new_files}".strip()

    snippets = []
    for path_str in file_paths:
        p = pathlib.Path(path_str)
        if p.exists() and p.is_file():
            snippets.append(f"### File: `{path_str}`\n```python\n{p.read_text()}\n```")
    return "\n\n".join(snippets)


def generate_doc(day: int, title: str, files: list[str], diff_only: bool) -> pathlib.Path:
    code_context = gather_context(files, diff_only)
    if not code_context:
        print("No Python changes or files found to document.")
        sys.exit(1)

    payload = {
        "model": DOC_MODEL,
        "temperature": 0.0,
        "max_tokens": 1800,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"Day {day}: {title}\n\nGenerate the AI & Architecture Study Guide from this implementation:\n\n{code_context}",
            },
        ],
    }

    print(f"Generating Day {day} study guide via {DOC_MODEL}...")
    with httpx.Client(timeout=60.0) as client:
        resp = client.post(OLLAMA_URL, json=payload)
        resp.raise_for_status()
        content = resp.json()["choices"][0]["message"]["content"]

    slug = title.lower().replace(" ", "-").replace("&", "and")
    out_path = pathlib.Path(f"docs/day-{day:02d}-{slug}.md")
    out_path.write_text(f"# Day {day}: {title}\n\n{content}\n")
    return out_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--day", type=int, required=True)
    parser.add_argument("--title", type=str, required=True)
    parser.add_argument("--files", nargs="*", default=[])
    parser.add_argument("--diff", action="store_true", help="Document only git diff + new files since last commit")
    args = parser.parse_args()

    doc_file = generate_doc(args.day, args.title, args.files, args.diff)
    print(f"Saved: {doc_file}")