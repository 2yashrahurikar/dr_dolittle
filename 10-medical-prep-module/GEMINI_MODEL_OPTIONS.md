# Gemini Model Options & Recommendations

**Reference**: [Gemini API Models Documentation](https://ai.google.dev/gemini-api/docs/models)

---

## ✅ Recommended Models

### 1. **gemini-2.5-flash** ⭐ **BEST CHOICE**

**Why**: Latest stable Flash model, best price-performance ratio

**Specs**:
- **Model Code**: `gemini-2.5-flash`
- **Status**: Stable
- **Token Limits**: 1,048,576 input / 65,536 output
- **Context Window**: 1M tokens
- **Capabilities**: 
  - ✅ Function calling
  - ✅ Structured outputs
  - ✅ Code execution
  - ✅ File search
  - ✅ Thinking mode
  - ✅ URL context
- **Best For**: Large-scale processing, low-latency, high-volume tasks, agentic use cases
- **Update**: June 2025
- **Knowledge Cutoff**: January 2025

**Quota**: Better free tier quotas than experimental models

---

### 2. **gemini-1.5-flash** ✅ **STABLE ALTERNATIVE**

**Why**: Well-tested, stable, reliable

**Specs**:
- **Model Code**: `gemini-1.5-flash` or `gemini-1.5-flash-latest`
- **Status**: Stable
- **Token Limits**: 1M+ input tokens
- **Best For**: Production use, reliable performance

**Quota**: Good free tier quotas

---

### 3. **gemini-2.5-pro** 🚀 **FOR COMPLEX REASONING**

**Why**: Most advanced model for complex problems

**Specs**:
- **Model Code**: `gemini-2.5-pro`
- **Status**: Stable
- **Token Limits**: 1,048,576 input / 65,536 output
- **Best For**: Complex reasoning, math, STEM, large datasets
- **Note**: More expensive, slower than Flash

**Use When**: You need the highest quality reasoning

---

## ❌ Avoid These Models

### **gemini-2.0-flash-exp** ❌ **EXPERIMENTAL**

**Why Avoid**:
- ❌ Experimental (not stable)
- ❌ Very strict free tier quotas (0 requests/min)
- ❌ Subject to change without notice
- ❌ Not suitable for production

**Status**: Experimental models have restrictive rate limits

---

## Model Comparison

| Model | Status | Token Limit | Best For | Quota | Recommendation |
|-------|--------|-------------|----------|-------|----------------|
| `gemini-2.5-flash` | ✅ Stable | 1M input | Price-performance | Good | ⭐ **BEST** |
| `gemini-1.5-flash` | ✅ Stable | 1M+ input | Production | Good | ✅ **GOOD** |
| `gemini-2.5-pro` | ✅ Stable | 1M input | Complex reasoning | Lower | 🚀 **ADVANCED** |
| `gemini-2.0-flash` | ✅ Stable | 1M input | General use | Good | ✅ **OK** |
| `gemini-2.0-flash-exp` | ❌ Experimental | 1M input | Testing only | Very strict | ❌ **AVOID** |

---

## Current Configuration

**Updated to**: `gemini-2.5-flash`

**Why**: 
- Latest stable Flash model
- Best price-performance
- Better quotas than experimental
- 1M token context window
- All capabilities we need

---

## How to Switch Models

### Option 1: Update `.env` File

```bash
# In server/.env
GEMINI_MODEL=gemini-2.5-flash
LLM_MODEL=gemini-2.5-flash
LLM_VALIDATION_MODEL=gemini-2.5-flash
```

### Option 2: Already Updated in `config.py`

The default is now `gemini-2.5-flash`. Just restart server.

---

## Model Capabilities We Use

### For Dialogue (Examiner):
- ✅ Function calling (not currently used, but available)
- ✅ Structured outputs (could use for better parsing)
- ✅ Text generation
- ✅ Context understanding

### For Evaluation (Judge):
- ✅ Structured outputs (for parsing scores)
- ✅ Text generation
- ✅ Context understanding
- ✅ Reasoning

**All models support these**, so any stable model works!

---

## Recommendation

**Use**: `gemini-2.5-flash`

**Reasons**:
1. ✅ Latest stable Flash model
2. ✅ Best price-performance
3. ✅ Better quotas than experimental
4. ✅ 1M token context (great for long dialogues)
5. ✅ All capabilities we need
6. ✅ Updated June 2025 (most recent)

---

## Alternative Options

If `gemini-2.5-flash` has issues:

1. **Fallback**: `gemini-1.5-flash-latest` (stable, well-tested)
2. **Higher Quality**: `gemini-2.5-pro` (if you need better reasoning)
3. **Older Stable**: `gemini-2.0-flash` (if 2.5 has issues)

---

**Status**: ✅ Config updated to `gemini-2.5-flash` - restart server to apply!

