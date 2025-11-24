# Quick Fix for LangChain Import Errors

## Problem
Getting `ModuleNotFoundError: No module named 'langchain.prompts'`

## Solution

The imports have been updated to use `langchain_core` instead of `langchain` for messages.

### Install Required Packages

```bash
cd server
source .venv/bin/activate  # or activate your venv
uv pip install langchain langchain-core langchain-google-genai
```

### Verify Installation

```bash
python -c "from langchain_core.messages import HumanMessage; print('✅ Imports work!')"
```

### What Changed

- ✅ Removed unused `ChatPromptTemplate` import
- ✅ Changed `from langchain.schema import ...` to `from langchain_core.messages import ...`
- ✅ Updated requirements.txt and pyproject.toml

The code should now work with the current LangChain structure.

