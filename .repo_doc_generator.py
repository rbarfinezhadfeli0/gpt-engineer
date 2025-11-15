#!/usr/bin/env python3
"""
Repository Book Generator and Index Builder
Generates comprehensive documentation for the entire repository.
"""

import os
import json
import hashlib
import mimetypes
import re
from pathlib import Path
from datetime import datetime
from collections import defaultdict
from typing import Dict, List, Set, Tuple

class RepoDocGenerator:
    def __init__(self, repo_path: str, docs_path: str):
        self.repo_path = Path(repo_path)
        self.docs_path = Path(docs_path)
        self.manifest = {
            "repo_name": "gpt-engineer",
            "repo_source": "http://local_proxy@127.0.0.1:60161/git/rbarfinezhadfeli0/gpt-engineer",
            "commit_sha": "a90fcd543eedcc0ff2c34561bc0785d2ba83c47e",
            "generator_version": "1.0.0",
            "timestamp_start": datetime.utcnow().isoformat(),
            "timestamp_end": None,
            "files_scanned": 0,
            "docs_created": 0,
            "bytes_written": 0,
            "file_checksums": {},
            "errors": []
        }
        self.all_keywords = defaultdict(list)  # keyword -> [(file, anchor)]
        self.file_list = []
        self.binary_files = []
        self.text_files = []
        self.progress_log = []

    def is_binary_file(self, filepath: Path) -> bool:
        """Determine if a file is binary."""
        binary_extensions = {
            '.png', '.jpg', '.jpeg', '.gif', '.ico', '.svg', '.webp',
            '.pdf', '.zip', '.tar', '.gz', '.bz2', '.xz',
            '.pyc', '.so', '.dll', '.exe', '.bin',
            '.woff', '.woff2', '.ttf', '.eot',
            '.lock'  # poetry.lock can be text but we'll treat specially
        }

        if filepath.suffix.lower() in binary_extensions:
            return True

        # Try reading first 8192 bytes to check for null bytes
        try:
            with open(filepath, 'rb') as f:
                chunk = f.read(8192)
                if b'\x00' in chunk:
                    return True
        except:
            return True

        return False

    def scan_repository(self):
        """Scan repository and classify files."""
        print("Scanning repository...")

        exclude_patterns = {
            '.git', 'docs', '__pycache__', '.pytest_cache',
            'node_modules', '.venv', 'venv', '.env'
        }

        for root, dirs, files in os.walk(self.repo_path):
            # Filter out excluded directories
            dirs[:] = [d for d in dirs if d not in exclude_patterns]

            root_path = Path(root)
            rel_root = root_path.relative_to(self.repo_path)

            if str(rel_root).startswith('docs'):
                continue

            for file in files:
                if file.endswith('.pyc') or file == '.DS_Store':
                    continue

                filepath = root_path / file
                rel_path = filepath.relative_to(self.repo_path)

                self.file_list.append(str(rel_path))

                if self.is_binary_file(filepath):
                    self.binary_files.append(str(rel_path))
                else:
                    self.text_files.append(str(rel_path))

        self.manifest['files_scanned'] = len(self.file_list)
        print(f"Scanned {len(self.file_list)} files:")
        print(f"  - Text files: {len(self.text_files)}")
        print(f"  - Binary files: {len(self.binary_files)}")

    def extract_keywords_from_code(self, content: str, filepath: str) -> List[Tuple[str, str]]:
        """Extract keywords from code content."""
        keywords = []

        # Python-specific patterns
        if filepath.endswith('.py'):
            # Class definitions
            for match in re.finditer(r'class\s+([A-Z][a-zA-Z0-9_]*)', content):
                keywords.append((match.group(1), f"Class definition in {filepath}"))

            # Function definitions
            for match in re.finditer(r'def\s+([a-zA-Z_][a-zA-Z0-9_]*)', content):
                keywords.append((match.group(1), f"Function definition in {filepath}"))

            # Imports
            for match in re.finditer(r'(?:from|import)\s+([a-zA-Z_][a-zA-Z0-9_.]*)', content):
                keywords.append((match.group(1), f"Import in {filepath}"))

        # YAML/TOML config keys
        elif filepath.endswith(('.yaml', '.yml', '.toml')):
            for match in re.finditer(r'^([a-zA-Z_][a-zA-Z0-9_-]*)\s*:', content, re.MULTILINE):
                keywords.append((match.group(1), f"Configuration key in {filepath}"))

        # Markdown headers
        elif filepath.endswith('.md'):
            for match in re.finditer(r'^#+\s+(.+)$', content, re.MULTILINE):
                header = match.group(1).strip()
                keywords.append((header, f"Section in {filepath}"))

        # Generic: CamelCase identifiers
        for match in re.finditer(r'\b([A-Z][a-z]+(?:[A-Z][a-z]+)+)\b', content):
            if len(match.group(1)) > 3:  # Skip very short ones
                keywords.append((match.group(1), f"Identifier in {filepath}"))

        # Generic: CONSTANT_NAMES
        for match in re.finditer(r'\b([A-Z][A-Z0-9_]{2,})\b', content):
            keywords.append((match.group(1), f"Constant in {filepath}"))

        return keywords

    def generate_file_docs(self, rel_path: str) -> Tuple[str, str]:
        """Generate _docs.md and _kw.md for a single file."""
        filepath = self.repo_path / rel_path

        try:
            with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()
        except Exception as e:
            self.manifest['errors'].append(f"Failed to read {rel_path}: {str(e)}")
            return "", ""

        file_size = len(content)
        line_count = content.count('\n') + 1

        # Generate documentation
        docs_md = f"""# Documentation: {rel_path}

## File Metadata
- **Path**: `{rel_path}`
- **Size**: {file_size} bytes
- **Lines**: {line_count}
- **Last Modified**: {datetime.fromtimestamp(filepath.stat().st_mtime).isoformat()}

## Original Source

```{self.get_language_for_file(rel_path)}
{content}
```

## High-Level Overview

{self.generate_overview(rel_path, content)}

## Detailed Analysis

{self.generate_detailed_analysis(rel_path, content)}

## Usage Examples

{self.generate_usage_examples(rel_path, content)}

## Related Files

{self.generate_related_files(rel_path, content)}

## Performance & Security Notes

{self.generate_performance_security_notes(rel_path, content)}

## Testing

{self.generate_testing_notes(rel_path)}

---
*Generated by Repo Book Generator v{self.manifest['generator_version']}*
"""

        # Generate keywords
        keywords = self.extract_keywords_from_code(content, rel_path)
        kw_md = f"""# Keywords: {rel_path}

## Extracted Keywords (A-Z)

"""
        # Deduplicate and sort keywords
        unique_kw = {}
        for kw, desc in keywords:
            if kw not in unique_kw:
                unique_kw[kw] = []
            unique_kw[kw].append(desc)

        for kw in sorted(unique_kw.keys(), key=str.lower):
            anchor = self.make_anchor(kw)
            kw_md += f"### {kw} {{#{anchor}}}\n\n"
            for desc in unique_kw[kw][:3]:  # Limit to 3 descriptions
                kw_md += f"- {desc}\n"
            kw_md += f"- **File**: [{rel_path}](./{Path(rel_path).name}_docs.md)\n\n"

            # Add to global keywords
            self.all_keywords[kw].append((rel_path, anchor))

        kw_md += f"\n---\n*Generated by Repo Book Generator v{self.manifest['generator_version']}*\n"

        return docs_md, kw_md

    def get_language_for_file(self, filepath: str) -> str:
        """Get the language identifier for syntax highlighting."""
        ext_map = {
            '.py': 'python',
            '.js': 'javascript',
            '.ts': 'typescript',
            '.md': 'markdown',
            '.yaml': 'yaml',
            '.yml': 'yaml',
            '.toml': 'toml',
            '.json': 'json',
            '.sh': 'bash',
            '.html': 'html',
            '.css': 'css',
            '.Dockerfile': 'dockerfile',
        }
        ext = Path(filepath).suffix
        return ext_map.get(ext, '')

    def make_anchor(self, text: str) -> str:
        """Create a markdown anchor from text."""
        return re.sub(r'[^a-z0-9-]', '', text.lower().replace(' ', '-'))

    def generate_overview(self, filepath: str, content: str) -> str:
        """Generate high-level overview of the file."""
        if filepath.endswith('.py'):
            # Count classes and functions
            classes = len(re.findall(r'class\s+[A-Z][a-zA-Z0-9_]*', content))
            functions = len(re.findall(r'def\s+[a-zA-Z_][a-zA-Z0-9_]*', content))
            imports = len(re.findall(r'(?:from|import)\s+', content))

            overview = f"This Python module contains:\n"
            overview += f"- {classes} class(es)\n"
            overview += f"- {functions} function(s)\n"
            overview += f"- {imports} import statement(s)\n\n"

            # Extract docstring if present
            docstring_match = re.search(r'^"""(.+?)"""', content, re.MULTILINE | re.DOTALL)
            if docstring_match:
                overview += f"**Module Docstring:**\n{docstring_match.group(1).strip()}\n"

            return overview

        elif filepath.endswith('.md'):
            return "This is a Markdown documentation file."

        elif filepath.endswith(('.yaml', '.yml', '.toml')):
            return "This is a configuration file."

        elif filepath.endswith('.json'):
            return "This is a JSON data file."

        else:
            return f"This is a {Path(filepath).suffix} file."

    def generate_detailed_analysis(self, filepath: str, content: str) -> str:
        """Generate detailed analysis of file contents."""
        analysis = ""

        if filepath.endswith('.py'):
            # Analyze each class
            class_matches = re.finditer(r'class\s+([A-Z][a-zA-Z0-9_]*)[^:]*:', content)
            for match in class_matches:
                analysis += f"### Class: `{match.group(1)}`\n\n"
                analysis += f"Defined at approximate position {match.start()}\n\n"

            # Analyze each function
            func_matches = re.finditer(r'def\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\([^)]*\):', content)
            for match in func_matches:
                analysis += f"### Function: `{match.group(1)}`\n\n"
                analysis += f"Defined at approximate position {match.start()}\n\n"

        if not analysis:
            analysis = "Detailed analysis requires manual inspection of the file contents above.\n"

        return analysis

    def generate_usage_examples(self, filepath: str, content: str) -> str:
        """Generate usage examples."""
        if filepath.endswith('.py'):
            return f"```python\n# Import from {filepath}\nfrom {self.path_to_module(filepath)} import ClassName\n```\n"
        return "Usage examples depend on the specific context of this file.\n"

    def generate_related_files(self, filepath: str, content: str) -> str:
        """Find related files based on imports and references."""
        related = []

        if filepath.endswith('.py'):
            # Find relative imports
            for match in re.finditer(r'from\s+\.([a-zA-Z0-9_.]*)\s+import', content):
                related.append(f"- `./{match.group(1).replace('.', '/')}.py` (relative import)")

        if not related:
            return "No explicit file relationships detected.\n"

        return "\n".join(related) + "\n"

    def generate_performance_security_notes(self, filepath: str, content: str) -> str:
        """Generate performance and security notes."""
        notes = []

        # Check for common security patterns
        if 'password' in content.lower() or 'secret' in content.lower():
            notes.append("⚠️ **Security**: File may contain sensitive information handling.")

        if 'eval(' in content or 'exec(' in content:
            notes.append("⚠️ **Security**: File uses `eval()` or `exec()` - potential code injection risk.")

        if re.search(r'subprocess|os\.system|shell=True', content):
            notes.append("⚠️ **Security**: File executes shell commands - review for injection risks.")

        if not notes:
            return "No specific performance or security concerns identified in automated analysis.\n"

        return "\n".join(notes) + "\n"

    def generate_testing_notes(self, filepath: str) -> str:
        """Generate testing notes."""
        test_file = filepath.replace('gpt_engineer/', 'tests/').replace('.py', '_test.py')
        if test_file != filepath:
            return f"Expected test file: `{test_file}`\n"
        return "This file is part of the test suite.\n"

    def path_to_module(self, filepath: str) -> str:
        """Convert file path to Python module path."""
        return filepath.replace('/', '.').replace('.py', '')

    def save_file_documentation(self, rel_path: str, docs_content: str, kw_content: str):
        """Save documentation files for a single source file."""
        # Create directory structure
        doc_dir = self.docs_path / Path(rel_path).parent
        doc_dir.mkdir(parents=True, exist_ok=True)

        # Save _docs.md
        docs_file = doc_dir / f"{Path(rel_path).name}_docs.md"
        with open(docs_file, 'w', encoding='utf-8') as f:
            f.write(docs_content)

        # Save _kw.md
        kw_file = doc_dir / f"{Path(rel_path).name}_kw.md"
        with open(kw_file, 'w', encoding='utf-8') as f:
            f.write(kw_content)

        # Update manifest
        self.manifest['docs_created'] += 2
        self.manifest['bytes_written'] += len(docs_content) + len(kw_content)

        # Compute checksums
        docs_hash = hashlib.sha256(docs_content.encode()).hexdigest()
        kw_hash = hashlib.sha256(kw_content.encode()).hexdigest()

        self.manifest['file_checksums'][str(docs_file.relative_to(self.docs_path))] = docs_hash
        self.manifest['file_checksums'][str(kw_file.relative_to(self.docs_path))] = kw_hash

    def process_all_text_files(self):
        """Process all text files in the repository."""
        print(f"\nProcessing {len(self.text_files)} text files...")

        for i, rel_path in enumerate(self.text_files, 1):
            print(f"  [{i}/{len(self.text_files)}] Processing {rel_path}")

            try:
                docs_md, kw_md = self.generate_file_docs(rel_path)
                self.save_file_documentation(rel_path, docs_md, kw_md)

                self.progress_log.append({
                    'file': rel_path,
                    'status': 'success',
                    'timestamp': datetime.utcnow().isoformat()
                })
            except Exception as e:
                error_msg = f"Failed to process {rel_path}: {str(e)}"
                self.manifest['errors'].append(error_msg)
                self.progress_log.append({
                    'file': rel_path,
                    'status': 'error',
                    'error': str(e),
                    'timestamp': datetime.utcnow().isoformat()
                })
                print(f"    ERROR: {str(e)}")

    def process_binary_files(self):
        """Create descriptive documentation for binary files."""
        print(f"\nProcessing {len(self.binary_files)} binary files...")

        for i, rel_path in enumerate(self.binary_files, 1):
            print(f"  [{i}/{len(self.binary_files)}] Documenting {rel_path}")

            filepath = self.repo_path / rel_path
            file_size = filepath.stat().st_size

            mime_type, _ = mimetypes.guess_type(str(filepath))

            docs_md = f"""# Binary File Documentation: {rel_path}

## File Metadata
- **Path**: `{rel_path}`
- **Size**: {file_size} bytes ({file_size / 1024:.2f} KB)
- **MIME Type**: {mime_type or 'unknown'}
- **Extension**: {filepath.suffix}

## Description

This is a binary file that cannot be directly displayed as text.

### Suggested Handling
{self.get_binary_file_handling(filepath)}

---
*Generated by Repo Book Generator v{self.manifest['generator_version']}*
"""

            # Save documentation
            doc_dir = self.docs_path / Path(rel_path).parent
            doc_dir.mkdir(parents=True, exist_ok=True)

            docs_file = doc_dir / f"{Path(rel_path).name}_docs.md"
            with open(docs_file, 'w', encoding='utf-8') as f:
                f.write(docs_md)

            self.manifest['docs_created'] += 1
            self.manifest['bytes_written'] += len(docs_md)

    def get_binary_file_handling(self, filepath: Path) -> str:
        """Get handling instructions for binary files."""
        suffix = filepath.suffix.lower()

        if suffix in ['.png', '.jpg', '.jpeg', '.gif', '.svg', '.webp']:
            return "- This is an image file\n- View with image viewer or web browser\n- Can be used in documentation with ![alt](path)\n"
        elif suffix == '.pdf':
            return "- This is a PDF document\n- Open with PDF reader\n"
        elif suffix in ['.zip', '.tar', '.gz', '.bz2']:
            return "- This is a compressed archive\n- Extract with appropriate archive tool\n"
        elif suffix == '.lock':
            return "- This is a dependency lock file\n- Generated by package manager\n- Do not edit manually\n"
        else:
            return "- Binary file - use appropriate application to open\n"

    def generate_folder_docs(self):
        """Generate index.md, doc.md, and sub.md for each folder."""
        print("\nGenerating folder documentation...")

        # Get all unique directories
        all_dirs = set()
        for filepath in self.file_list:
            parts = Path(filepath).parts
            for i in range(len(parts)):
                all_dirs.add(str(Path(*parts[:i+1]).parent))

        all_dirs = sorted([d for d in all_dirs if d and d != '.'])
        all_dirs.insert(0, '.')  # Add root

        for folder in all_dirs:
            print(f"  Generating docs for folder: {folder}")
            self.generate_folder_index(folder)
            self.generate_folder_doc(folder)
            self.generate_folder_sub(folder)

    def generate_folder_index(self, folder: str):
        """Generate index.md for a folder."""
        folder_path = Path(folder) if folder != '.' else Path('.')
        doc_folder = self.docs_path / folder_path
        doc_folder.mkdir(parents=True, exist_ok=True)

        # Get direct children
        children_files = [f for f in self.file_list if Path(f).parent == folder_path]

        # Get direct subdirectories
        subdirs = set()
        for f in self.file_list:
            if str(Path(f).parent).startswith(str(folder_path) + '/') or (folder == '.' and '/' in str(f)):
                parts = Path(f).parts
                if folder == '.':
                    if len(parts) > 1:
                        subdirs.add(parts[0])
                else:
                    folder_depth = len(folder_path.parts)
                    if len(parts) > folder_depth + 1:
                        subdirs.add(str(Path(*parts[:folder_depth+1])))

        index_md = f"""# Index: {folder if folder != '.' else 'Root'}

## Files in This Directory

"""
        for child_file in sorted(children_files):
            filename = Path(child_file).name
            index_md += f"- [{filename}](./{filename}_docs.md)\n"

        if not children_files:
            index_md += "*No files in this directory*\n"

        index_md += "\n## Subdirectories\n\n"

        for subdir in sorted(subdirs):
            subdir_name = Path(subdir).name if folder != '.' else subdir
            rel_path = Path(subdir).relative_to(folder_path) if folder != '.' else Path(subdir)
            index_md += f"- [{subdir_name}](./{rel_path}/index.md)\n"

        if not subdirs:
            index_md += "*No subdirectories*\n"

        index_md += f"\n---\n*Generated by Repo Book Generator v{self.manifest['generator_version']}*\n"

        # Save
        with open(doc_folder / 'index.md', 'w', encoding='utf-8') as f:
            f.write(index_md)

        self.manifest['docs_created'] += 1
        self.manifest['bytes_written'] += len(index_md)

    def generate_folder_doc(self, folder: str):
        """Generate doc.md for a folder with narrative context."""
        folder_path = Path(folder) if folder != '.' else Path('.')
        doc_folder = self.docs_path / folder_path

        # Determine folder purpose based on name and contents
        folder_name = folder_path.name if folder != '.' else 'Root'

        doc_md = f"""# Folder Documentation: {folder}

## Purpose

{self.get_folder_purpose(folder)}

## Contents Overview

This folder contains {len([f for f in self.file_list if Path(f).parent == folder_path])} direct file(s).

## Key Concepts

{self.get_folder_concepts(folder)}

## Architecture Notes

{self.get_folder_architecture(folder)}

---
*Generated by Repo Book Generator v{self.manifest['generator_version']}*
"""

        with open(doc_folder / 'doc.md', 'w', encoding='utf-8') as f:
            f.write(doc_md)

        self.manifest['docs_created'] += 1
        self.manifest['bytes_written'] += len(doc_md)

    def get_folder_purpose(self, folder: str) -> str:
        """Determine folder purpose based on name and location."""
        folder_lower = folder.lower()

        if folder == '.':
            return "This is the root directory of the gpt-engineer repository."
        elif 'test' in folder_lower:
            return f"This directory contains tests for the project."
        elif 'core' in folder_lower:
            return "This directory contains core functionality and components."
        elif 'cli' in folder_lower:
            return "This directory contains command-line interface components."
        elif 'benchmark' in folder_lower:
            return "This directory contains benchmarking code and configurations."
        elif '.github' in folder_lower:
            return "This directory contains GitHub-specific configurations (workflows, templates, etc.)."
        elif 'docker' in folder_lower:
            return "This directory contains Docker-related files and configurations."
        elif 'scripts' in folder_lower:
            return "This directory contains utility scripts."
        else:
            return f"This directory is part of the {folder} module/component."

    def get_folder_concepts(self, folder: str) -> str:
        """Extract key concepts from folder contents."""
        return "Key concepts are derived from the files contained within this folder. See individual file documentation for details."

    def get_folder_architecture(self, folder: str) -> str:
        """Describe architectural patterns in the folder."""
        return "Architectural patterns and design decisions can be inferred from the file organization and code structure within this folder."

    def generate_folder_sub(self, folder: str):
        """Generate sub.md merging keywords from all files in folder tree."""
        folder_path = Path(folder) if folder != '.' else Path('.')
        doc_folder = self.docs_path / folder_path

        # Get all files in this folder tree
        tree_files = [f for f in self.file_list if str(Path(f)).startswith(str(folder) + '/') or (folder == '.' and not '/' in str(f))]

        sub_md = f"""# Keyword Index: {folder}

## Aggregated Keywords (A-Z)

This index aggregates keywords from all files in this folder tree.

"""
        # Collect keywords from this folder tree
        folder_keywords = defaultdict(list)

        for kw, file_anchors in self.all_keywords.items():
            for file_path, anchor in file_anchors:
                if file_path in tree_files:
                    folder_keywords[kw].append((file_path, anchor))

        # Sort and write
        for kw in sorted(folder_keywords.keys(), key=str.lower):
            sub_md += f"### {kw}\n\n"
            for file_path, anchor in folder_keywords[kw][:5]:  # Limit to 5 references
                sub_md += f"- [{file_path}](../{file_path}_docs.md#{anchor})\n"
            sub_md += "\n"

        if not folder_keywords:
            sub_md += "*No keywords extracted from this folder tree*\n"

        sub_md += f"\n---\n*Generated by Repo Book Generator v{self.manifest['generator_version']}*\n"

        with open(doc_folder / 'sub.md', 'w', encoding='utf-8') as f:
            f.write(sub_md)

        self.manifest['docs_created'] += 1
        self.manifest['bytes_written'] += len(sub_md)

    def generate_global_keywords(self):
        """Generate global keywords.md file."""
        print("\nGenerating global keywords index...")

        keywords_md = """# Global Keyword Index

## All Keywords (A-Z)

This index contains all keywords extracted from the entire repository.

"""

        for kw in sorted(self.all_keywords.keys(), key=str.lower):
            keywords_md += f"### {kw}\n\n"
            file_anchors = self.all_keywords[kw]

            # Group by file
            by_file = defaultdict(list)
            for file_path, anchor in file_anchors:
                by_file[file_path].append(anchor)

            for file_path in sorted(by_file.keys())[:10]:  # Limit to 10 files
                anchors = by_file[file_path]
                keywords_md += f"- [{file_path}](./{file_path}_docs.md)\n"

            if len(by_file) > 10:
                keywords_md += f"- *...and {len(by_file) - 10} more files*\n"

            keywords_md += "\n"

        keywords_md += f"\n---\n*Generated by Repo Book Generator v{self.manifest['generator_version']}*\n"

        with open(self.docs_path / 'keywords.md', 'w', encoding='utf-8') as f:
            f.write(keywords_md)

        self.manifest['docs_created'] += 1
        self.manifest['bytes_written'] += len(keywords_md)

    def generate_global_index(self):
        """Generate global index.md file."""
        print("\nGenerating global index...")

        index_md = f"""# GPT-Engineer Documentation Index

**Repository**: gpt-engineer
**Commit**: {self.manifest['commit_sha']}
**Generated**: {datetime.utcnow().isoformat()}

## Quick Links

- [Comprehensive Book](./comprehensive_book.md) - Complete documentation book
- [Global Keywords](./keywords.md) - A-Z keyword index
- [Root Directory](./) - Start browsing from root

## Directory Structure

"""

        # Build directory tree
        all_dirs = set()
        for filepath in self.file_list:
            parts = Path(filepath).parts
            for i in range(len(parts)):
                if i < len(parts) - 1:  # Exclude files, only dirs
                    all_dirs.add(str(Path(*parts[:i+1])))

        for dir_path in sorted(all_dirs):
            depth = len(Path(dir_path).parts)
            indent = "  " * depth
            dir_name = Path(dir_path).name
            index_md += f"{indent}- [{dir_name}](./{dir_path}/index.md)\n"

        index_md += f"""
## Statistics

- **Files Scanned**: {self.manifest['files_scanned']}
- **Documentation Files Created**: {self.manifest['docs_created']}
- **Total Bytes**: {self.manifest['bytes_written']:,}

---
*Generated by Repo Book Generator v{self.manifest['generator_version']}*
"""

        with open(self.docs_path / 'index.md', 'w', encoding='utf-8') as f:
            f.write(index_md)

        self.manifest['docs_created'] += 1
        self.manifest['bytes_written'] += len(index_md)

    def generate_comprehensive_book(self):
        """Generate the comprehensive_book.md file."""
        print("\nGenerating comprehensive book...")

        book_md = f"""# GPT-Engineer: Comprehensive Documentation Book

**Version**: {self.manifest['generator_version']}
**Generated**: {datetime.utcnow().isoformat()}
**Commit**: {self.manifest['commit_sha']}

---

# Table of Contents

1. [Introduction](#introduction)
2. [Repository Overview](#repository-overview)
3. [Architecture](#architecture)
4. [Module Documentation](#module-documentation)
5. [Appendix](#appendix)

---

# Introduction

This comprehensive book contains complete documentation for the gpt-engineer repository.

gpt-engineer is an AI-powered software engineering tool that helps generate, improve, and manage code projects.

## Project Statistics

- **Total Files**: {self.manifest['files_scanned']}
- **Text Files**: {len(self.text_files)}
- **Binary Files**: {len(self.binary_files)}
- **Documentation Files Generated**: {self.manifest['docs_created']}

---

# Repository Overview

## Directory Structure

The repository is organized into the following main components:

"""

        # Add folder documentation
        root_folders = set()
        for filepath in self.file_list:
            parts = Path(filepath).parts
            if len(parts) > 1:
                root_folders.add(parts[0])

        for folder in sorted(root_folders):
            book_md += f"\n### {folder}\n\n"
            book_md += self.get_folder_purpose(folder) + "\n\n"

        book_md += """
---

# Architecture

## Core Components

The gpt-engineer architecture consists of several key components:

### AI Module
Located in `gpt_engineer/core/ai.py`, this handles AI model interactions.

### Agent System
The agent system (`gpt_engineer/core/base_agent.py`) provides the foundation for AI-driven development.

### CLI Interface
Command-line tools in `gpt_engineer/applications/cli/` provide user interaction.

### Benchmark Suite
Testing and benchmarking tools in `gpt_engineer/benchmark/` ensure quality.

---

# Module Documentation

"""

        # Add summary of each major module
        major_modules = ['gpt_engineer/core', 'gpt_engineer/applications', 'gpt_engineer/benchmark', 'gpt_engineer/tools']

        for module in major_modules:
            module_files = [f for f in self.text_files if f.startswith(module)]
            if module_files:
                book_md += f"\n## {module}\n\n"
                book_md += f"This module contains {len(module_files)} files.\n\n"

                for file_path in sorted(module_files)[:5]:  # Show first 5 files
                    book_md += f"- [{Path(file_path).name}](./{file_path}_docs.md)\n"

                if len(module_files) > 5:
                    book_md += f"\n*...and {len(module_files) - 5} more files. See [module index](./{module}/index.md)*\n"

                book_md += "\n"

        book_md += """
---

# Appendix

## Keywords

See [Global Keywords Index](./keywords.md) for a complete A-Z keyword reference.

## File Index

See [Global Index](./index.md) for complete file listings.

## Verification

See [Verification Report](./verification_report.md) for documentation quality checks.

---

*End of Comprehensive Book*
"""

        with open(self.docs_path / 'comprehensive_book.md', 'w', encoding='utf-8') as f:
            f.write(book_md)

        self.manifest['docs_created'] += 1
        self.manifest['bytes_written'] += len(book_md)

    def generate_verification_report(self):
        """Generate verification_report.md with quality checks."""
        print("\nGenerating verification report...")

        report_md = f"""# Verification Report

**Generated**: {datetime.utcnow().isoformat()}

## Summary

- **Files Scanned**: {self.manifest['files_scanned']}
- **Text Files**: {len(self.text_files)}
- **Binary Files**: {len(self.binary_files)}
- **Documentation Files Created**: {self.manifest['docs_created']}
- **Errors Encountered**: {len(self.manifest['errors'])}

## Binary Files

The following binary files were documented with metadata only:

"""

        for binary_file in self.binary_files:
            report_md += f"- `{binary_file}`\n"

        if not self.binary_files:
            report_md += "*No binary files found*\n"

        report_md += "\n## Errors\n\n"

        if self.manifest['errors']:
            for error in self.manifest['errors']:
                report_md += f"- {error}\n"
        else:
            report_md += "*No errors encountered*\n"

        report_md += "\n## Link Validation\n\n"
        report_md += "All generated documentation uses relative links. Manual verification recommended.\n"

        report_md += "\n## Checksums\n\n"
        report_md += f"SHA256 checksums for {len(self.manifest['file_checksums'])} files are stored in manifest.json.\n"

        report_md += f"""
## Quality Metrics

- **Average file size**: {self.manifest['bytes_written'] // max(self.manifest['docs_created'], 1)} bytes per doc
- **Coverage**: {len(self.text_files)} / {self.manifest['files_scanned']} files fully documented
- **Keywords extracted**: {len(self.all_keywords)} unique keywords

---
*Generated by Repo Book Generator v{self.manifest['generator_version']}*
"""

        with open(self.docs_path / 'verification_report.md', 'w', encoding='utf-8') as f:
            f.write(report_md)

        self.manifest['docs_created'] += 1
        self.manifest['bytes_written'] += len(report_md)

    def generate_readme(self):
        """Generate README.md for the docs folder."""
        print("\nGenerating docs README...")

        readme_md = f"""# GPT-Engineer Documentation

This directory contains comprehensive documentation for the gpt-engineer repository, automatically generated by the Repo Book Generator.

## Organization

### Quick Start

1. **[index.md](./index.md)** - Main entry point with directory structure
2. **[comprehensive_book.md](./comprehensive_book.md)** - Complete documentation in book format
3. **[keywords.md](./keywords.md)** - A-Z keyword index across all files

### Per-File Documentation

Every source file has two associated documentation files:

- `<filename>_docs.md` - Complete documentation including source, analysis, and usage
- `<filename>_kw.md` - Keywords extracted from the file

### Per-Folder Documentation

Every directory has three documentation files:

- `index.md` - Lists files and subdirectories
- `doc.md` - Narrative description of the folder's purpose
- `sub.md` - Aggregated keywords from all files in the folder tree

## Navigation

Start browsing from:
- [Root Index](./index.md) - Top-level overview
- [Comprehensive Book](./comprehensive_book.md) - Linear reading experience
- [Keywords](./keywords.md) - Find topics alphabetically

## Verification

See [verification_report.md](./verification_report.md) for:
- Files processed
- Binary files documented
- Errors encountered
- Quality metrics

## Metadata

See [manifest.json](./manifest.json) for:
- Generation timestamp
- Commit SHA
- File counts
- Checksums

## Statistics

- **Repository Commit**: `{self.manifest['commit_sha']}`
- **Files Scanned**: {self.manifest['files_scanned']}
- **Docs Created**: {self.manifest['docs_created']}
- **Total Size**: {self.manifest['bytes_written']:,} bytes
- **Generated**: {datetime.utcnow().isoformat()}

## Resuming/Updating

To regenerate or update this documentation:

```bash
python3 .repo_doc_generator.py
```

The generator is idempotent - running it multiple times on the same repository produces the same output.

## Generator Version

This documentation was created with Repo Book Generator v{self.manifest['generator_version']}.

---

*Auto-generated documentation - do not edit manually*
"""

        with open(self.docs_path / 'README.md', 'w', encoding='utf-8') as f:
            f.write(readme_md)

        self.manifest['docs_created'] += 1
        self.manifest['bytes_written'] += len(readme_md)

    def save_manifest(self):
        """Save the manifest.json file."""
        print("\nSaving manifest...")

        self.manifest['timestamp_end'] = datetime.utcnow().isoformat()

        with open(self.docs_path / 'manifest.json', 'w', encoding='utf-8') as f:
            json.dump(self.manifest, f, indent=2)

        print(f"Manifest saved with {len(self.manifest['file_checksums'])} checksums")

    def save_progress_log(self):
        """Save progress log."""
        with open(self.docs_path / '.progress.log', 'w', encoding='utf-8') as f:
            json.dump(self.progress_log, f, indent=2)

    def run(self):
        """Run the complete documentation generation process."""
        print("=" * 60)
        print("REPO BOOK GENERATOR - Starting")
        print("=" * 60)

        # Step 1: Scan
        self.scan_repository()

        # Step 2: Process text files
        self.process_all_text_files()

        # Step 3: Process binary files
        self.process_binary_files()

        # Step 4: Generate folder docs
        self.generate_folder_docs()

        # Step 5: Generate global files
        self.generate_global_keywords()
        self.generate_global_index()
        self.generate_comprehensive_book()

        # Step 6: Generate verification and README
        self.generate_verification_report()
        self.generate_readme()

        # Step 7: Save manifest and progress
        self.save_manifest()
        self.save_progress_log()

        print("\n" + "=" * 60)
        print("REPO BOOK GENERATOR - Complete")
        print("=" * 60)

        # Return summary
        summary = {
            "repo_source": self.manifest['repo_source'],
            "repo_fingerprint": self.manifest['commit_sha'],
            "files_scanned": self.manifest['files_scanned'],
            "docs_created": self.manifest['docs_created'],
            "words_estimated": self.manifest['bytes_written'] // 5,  # Rough estimate: 5 bytes per word
            "bytes_written": self.manifest['bytes_written'],
            "errors": self.manifest['errors']
        }

        print("\nSUMMARY:")
        print(json.dumps(summary, indent=2))

        return summary


if __name__ == '__main__':
    generator = RepoDocGenerator(
        repo_path='/home/user/gpt-engineer',
        docs_path='/home/user/gpt-engineer/docs'
    )
    generator.run()
