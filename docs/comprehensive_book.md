# GPT-Engineer: Comprehensive Documentation Book

**Version**: 1.0.0
**Generated**: 2025-11-15T12:47:33.252743
**Commit**: a90fcd543eedcc0ff2c34561bc0785d2ba83c47e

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

- **Total Files**: 162
- **Text Files**: 159
- **Binary Files**: 3
- **Documentation Files Generated**: 422

---

# Repository Overview

## Directory Structure

The repository is organized into the following main components:


### .github

This directory contains GitHub-specific configurations (workflows, templates, etc.).


### docker

This directory contains Docker-related files and configurations.


### gpt_engineer

This directory is part of the gpt_engineer module/component.


### projects

This directory is part of the projects module/component.


### scripts

This directory contains utility scripts.


### tests

This directory contains tests for the project.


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


## gpt_engineer/core

This module contains 23 files.

- [__init__.py](./gpt_engineer/core/__init__.py_docs.md)
- [ai.py](./gpt_engineer/core/ai.py_docs.md)
- [base_agent.py](./gpt_engineer/core/base_agent.py_docs.md)
- [base_execution_env.py](./gpt_engineer/core/base_execution_env.py_docs.md)
- [base_memory.py](./gpt_engineer/core/base_memory.py_docs.md)

*...and 18 more files. See [module index](./gpt_engineer/core/index.md)*


## gpt_engineer/applications

This module contains 7 files.

- [__init__.py](./gpt_engineer/applications/__init__.py_docs.md)
- [__init__.py](./gpt_engineer/applications/cli/__init__.py_docs.md)
- [cli_agent.py](./gpt_engineer/applications/cli/cli_agent.py_docs.md)
- [collect.py](./gpt_engineer/applications/cli/collect.py_docs.md)
- [file_selector.py](./gpt_engineer/applications/cli/file_selector.py_docs.md)

*...and 2 more files. See [module index](./gpt_engineer/applications/index.md)*


## gpt_engineer/benchmark

This module contains 14 files.

- [__init__.py](./gpt_engineer/benchmark/__init__.py_docs.md)
- [__main__.py](./gpt_engineer/benchmark/__main__.py_docs.md)
- [bench_config.py](./gpt_engineer/benchmark/bench_config.py_docs.md)
- [load.py](./gpt_engineer/benchmark/benchmarks/apps/load.py_docs.md)
- [problem.py](./gpt_engineer/benchmark/benchmarks/apps/problem.py_docs.md)

*...and 9 more files. See [module index](./gpt_engineer/benchmark/index.md)*


## gpt_engineer/tools

This module contains 3 files.

- [__init__.py](./gpt_engineer/tools/__init__.py_docs.md)
- [custom_steps.py](./gpt_engineer/tools/custom_steps.py_docs.md)
- [supported_languages.py](./gpt_engineer/tools/supported_languages.py_docs.md)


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
