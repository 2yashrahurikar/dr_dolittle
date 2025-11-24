# Phases 13-15: Deployment & Cleanup Guide

**Status**: Ready for deployment

---

## Phase 13: Fix Issues & Optimize

**When**: After Phase 12 testing

### What to Do

1. **Review Test Results**
   - Check all test results from Phase 12
   - Identify issues and performance problems
   - Prioritize fixes

2. **Fix Issues**
   - Fix bugs found in testing
   - Optimize slow components
   - Improve error handling
   - Add missing logging

3. **Re-test**
   - Re-run tests after fixes
   - Verify issues are resolved
   - Check performance improvements

### Common Fixes

**Performance Issues:**
- Optimize context management
- Add caching where appropriate
- Reduce LLM calls if possible

**Error Handling:**
- Add try-catch blocks
- Improve error messages
- Add retry logic

**Logging:**
- Add debug logs
- Improve error logs
- Add performance metrics

### Checklist

- [ ] All critical bugs fixed
- [ ] Performance acceptable
- [ ] Error handling improved
- [ ] Logging comprehensive
- [ ] Re-tested successfully

---

## Phase 14: Enable in Production

**When**: After Phase 13 (or Phase 12 if no issues)

### Pre-Deployment Checklist

- [ ] All tests pass
- [ ] No critical bugs
- [ ] Performance acceptable
- [ ] Error handling robust
- [ ] Rollback plan ready
- [ ] Monitoring in place

### Deployment Steps

#### Step 1: Enable Feature Flag

**Production Config:**
```python
# In server/app/core/config.py (production)
USE_LANGGRAPH_WORKFLOWS: bool = True
```

**Or via environment variable:**
```bash
# Production .env
USE_LANGGRAPH_WORKFLOWS=true
```

#### Step 2: Deploy

```bash
# Deploy to production
# Restart server
```

#### Step 3: Monitor

**First 24-48 Hours:**
- Monitor error logs
- Check response times
- Watch for user complaints
- Monitor system resources

**Metrics to Watch:**
- Error rate (should be <1%)
- Response time (should be acceptable)
- Memory usage
- CPU usage
- User feedback

#### Step 4: Have Rollback Ready

**If Issues Occur:**
1. Set `USE_LANGGRAPH_WORKFLOWS=false`
2. Restart server
3. System uses old service
4. Investigate issues
5. Fix and re-deploy

### Rollback Triggers

**Immediate Rollback If:**
- Critical errors (>5% error rate)
- System crashes
- Data corruption
- Performance degradation (>50% slower)
- Multiple user complaints

### Success Criteria

- ✅ No critical errors
- ✅ Performance acceptable
- ✅ No user complaints
- ✅ All features working
- ✅ Stable for 48+ hours

---

## Phase 15: Remove Old Services

**When**: After 2-4 weeks of stable production use

### Prerequisites

- ✅ Feature flag enabled for 2-4 weeks
- ✅ No critical issues
- ✅ No rollbacks needed
- ✅ Team confident in new system

### What to Remove

**Files to Delete:**
```bash
# After stable period
rm server/app/services/medical_prep/dialogue_service.py
rm server/app/services/medical_prep/examiner_service.py
# Note: Keep services that became agents (heuristic, LLM, safety gate, scoring)
```

**Files to Keep:**
- `heuristic_evaluation_service.py` (used by agent)
- `llm_evaluation_service.py` (used by agent)
- `safety_gate_service.py` (used by agent)
- `scoring_service.py` (used by agent)
- `disclosure_service.py` (used by agent)
- `phase_transition_service.py` (used by agent)
- `session_service.py` (still needed)

### Steps

#### Step 1: Update Adapters

Remove old service references from adapters:

```python
# In dialogue_service_adapter.py
# Remove: self.old_service = DialogueService()
# Keep only workflow path
```

#### Step 2: Remove Imports

Remove unused imports from:
- Adapters
- API routes
- Other files

#### Step 3: Clean Up

- Remove old service files
- Update documentation
- Remove feature flag (or keep for future use)

#### Step 4: Test

- Full regression testing
- Verify no broken imports
- Test all features
- Check logs

### Risk Mitigation

**Before Removing:**
- ✅ Backup old service files (git history)
- ✅ Can restore from git if needed
- ✅ Test thoroughly before removing
- ✅ Have rollback plan

**After Removing:**
- ✅ Monitor closely for 1 week
- ✅ Be ready to restore if needed

---

## Summary Timeline

```
Phase 12: Testing (1-2 days)
    ↓
Phase 13: Fix Issues (1-3 days, if needed)
    ↓
Phase 14: Production (Deploy + Monitor 48 hours)
    ↓
[2-4 weeks stable operation]
    ↓
Phase 15: Remove Old Code (1 day)
```

---

## Current Status

**You're at**: Phase 12 (Testing)

**Next Steps**:
1. Test the implementation (Phase 12)
2. Fix any issues (Phase 13)
3. Deploy to production (Phase 14)
4. Remove old code after stable period (Phase 15)

---

**All phases are ready!** 🚀

