# record — Capture State & Decisions

Document system state, decisions, learnings, and context for future continuity.

## What This Does

Maintains living documentation of the pool's evolution, decisions made, and lessons learned.

## Usage

Run after:
- Completing a feature
- Fixing a bug
- Making a decision
- Learning something important
- Major changes to system
- End of work session

## Documentation Files

### .pool/CULTURE_LOG.md
**Purpose:** Track active development work

**When to update:**
- Starting new feature
- Completing feature
- Pausing work
- Changing direction

**Format:**
```markdown
## [Date] - Feature: [Name]
**Status:** Planning | In Progress | Complete | Paused
**Layer:** Backend | Frontend | Both | Integration
**Scope:** Brief description

**Implementation:**
- What was built
- Files changed
- Approach taken

**Testing:** How it was tested
**Notes:** Learnings, gotchas, context
**Next Steps:** If incomplete
```

### .pool/CONTAMINATION_LOG.md
**Purpose:** Track issues and resolutions

**When to update:**
- Bug discovered
- Issue resolved
- Workaround applied
- Prevention strategy identified

**Format:**
```markdown
## [Date] - Issue: [Brief Description]
**Status:** Investigating | Resolved | Workaround | Recurring
**Layer:** Backend | Frontend | Data | Integration
**Severity:** Critical | High | Medium | Low

**Symptoms:**
- What was broken
- Error messages
- Affected features

**Root Cause:** What caused it
**Fix Applied:** What was done
**Prevention:** How to avoid in future
**Related Issues:** Links to similar problems
```

### .pool/POOL_MEMORY.md
**Purpose:** Persistent context and decisions

**When to update:**
- Architectural decision
- Pattern established
- Convention chosen
- Important context
- Design rationale

**Format:**
```markdown
## Decisions

### [Date] - Decision: [Topic]
**Context:** Why this decision was needed
**Options Considered:**
- Option A: pros/cons
- Option B: pros/cons
**Chosen:** Option A
**Rationale:** Why this was chosen
**Implications:** What this means going forward

## Patterns

### [Pattern Name]
**When to use:** Situations where this applies
**How to implement:** Steps to follow
**Example:** Code or usage example
**Avoid:** Common mistakes

## Context

### [Topic]
**Background:** Important context
**Current State:** Where we are now
**Constraints:** Limitations to remember
**Future:** Where this might go
```

### .pool/SYSTEM_MAP.md
**Purpose:** Current architecture overview

**When to update:**
- New file added
- Structure changed
- Integration point added
- Dependency added

**Format:**
```markdown
## Architecture

### Backend
- Files and their purposes
- Key functions
- Data flow

### Frontend
- Component organization
- Store structure
- Route mapping

### Integration
- API endpoints
- Data contracts
- Proxy configuration

## Dependencies

### Backend
- Package: purpose

### Frontend
- Package: purpose

## Data Flow

[Diagrams or descriptions of how data moves]
```

### .pool/WORKFLOWS.md
**Purpose:** Common operational workflows

**When to update:**
- New workflow established
- Process improved
- Best practice identified

**Format:**
```markdown
## Workflow: [Name]

**Purpose:** What this accomplishes
**When to use:** Situations where this applies

**Steps:**
1. Step one
2. Step two
3. Step three

**Example:**
[Concrete example with commands]

**Tips:**
- Helpful hints
- Common pitfalls
- Optimizations
```

## Recording Procedures

### After Feature Development

```bash
# 1. Update CULTURE_LOG.md
```markdown
## 2025-12-29 - Feature: Tag Network Visualization
**Status:** Complete ✅
**Layer:** Frontend
**Scope:** Added interactive tag co-occurrence network graph

**Implementation:**
- Created TagNetwork.svelte component
- Used Plotly network graph
- Processes tags from all matter
- Shows connections between frequently co-occurring tags

**Files Changed:**
- frontend/src/lib/components/viz/TagNetwork.svelte
- frontend/src/routes/visualize/+page.svelte

**Testing:** 
- Tested with 64 matter entries
- Verified tag connections accurate
- Checked responsive behavior
- Confirmed expand/collapse works

**Notes:**
- Plotly network graphs require specific data structure
- Had to calculate co-occurrence manually
- Performance good up to ~100 unique tags
```

# 2. Update POOL_MEMORY.md if architectural
```markdown
## Patterns

### Plotly Chart Component Pattern
**When to use:** Creating new visualizations
**How to implement:**
1. Import plotly.js-dist-min
2. Create div with bind:this
3. Use onMount for initialization
4. Style with CSS custom properties
5. Make responsive with config

**Example:** See TagNetwork.svelte
**Avoid:** Don't call Plotly.newPlot in reactive statements
```

# 3. Update SUBSTRATE.md if structure changed
# (Only if new directories or major files added)
```

### After Bug Fix

```bash
# Update CONTAMINATION_LOG.md
```markdown
## 2025-12-29 - Issue: Data Not Showing in Frontend
**Status:** Resolved ✅
**Layer:** Data
**Severity:** High

**Symptoms:**
- Import successful but matter list empty
- API returned empty array
- CSV file existed with data

**Root Cause:**
- Backend was reading from /api/data/ (auto-generated empty)
- Actual data was in /data/ (project root)
- Path mismatch between operations.py and routes

**Fix Applied:**
- Removed /api/data/ directory
- Updated operations.py to use absolute path
- Copied data to correct location
- Restarted backend

**Prevention:**
- Use absolute paths relative to project root
- Document data directory location in SUBSTRATE.md
- Add data directory check to tend command

**Related Issues:** None (first occurrence)
```

### After Decision

```bash
# Update POOL_MEMORY.md
```markdown
## Decisions

### 2025-12-29 - Decision: Single Data Directory
**Context:** Had confusion with multiple data directories
**Options Considered:**
- A: Keep /api/data/ for backend, separate from /data/
- B: Use single /data/ at project root
- C: Use /api/data/ for everything

**Chosen:** Option B - Single /data/ at project root

**Rationale:**
- Simpler mental model
- Easier backups (one location)
- Frontend and backend share same source
- Less confusion about which is authoritative

**Implications:**
- All code must use absolute paths to /data/
- Both servers must have access to same directory
- Backups only need to cover one location
- Documentation should emphasize this structure
```

### End of Session

```bash
# Quick session summary in CULTURE_LOG.md
```markdown
## 2025-12-29 - Session Summary
**Duration:** 3 hours
**Focus:** Frontend build completion, data sync fixes

**Completed:**
- ✅ All 7 phases of frontend implementation
- ✅ Fixed data directory confusion
- ✅ Created governance documentation
- ✅ Set up .cursor/commands

**Current State:**
- Frontend fully functional
- Backend serving data correctly
- Minor issue with observe_pool() (pandas crash)
- All other features working

**Next Session:**
- Fix observe_pool() pandas issue
- Test synthesis creation flow
- Add more visualizations if desired
- Consider mobile optimization
```

## What to Record

### Always Record
- Feature completions
- Bug fixes
- Architectural decisions
- Breaking changes
- Data schema changes
- API contract changes
- Lessons learned
- Workarounds applied

### Sometimes Record
- Minor tweaks
- Style updates
- Refactoring
- Documentation updates
- Dependency updates

### Don't Record
- Typo fixes
- Formatting changes
- Comment updates
- Trivial changes

## Recording Templates

### Feature Template
```markdown
## [Date] - Feature: [Name]
**Status:** Complete ✅
**Layer:** 
**Scope:** 
**Implementation:** 
**Files Changed:** 
**Testing:** 
**Notes:** 
```

### Bug Template
```markdown
## [Date] - Issue: [Name]
**Status:** Resolved ✅
**Layer:** 
**Severity:** 
**Symptoms:** 
**Root Cause:** 
**Fix Applied:** 
**Prevention:** 
```

### Decision Template
```markdown
### [Date] - Decision: [Topic]
**Context:** 
**Options Considered:** 
**Chosen:** 
**Rationale:** 
**Implications:** 
```

### Pattern Template
```markdown
### [Pattern Name]
**When to use:** 
**How to implement:** 
**Example:** 
**Avoid:** 
```

## Review Schedule

### Daily
- Update CULTURE_LOG with work done
- Note any issues in CONTAMINATION_LOG
- Quick session summary

### Weekly
- Review CULTURE_LOG, archive completed items
- Review CONTAMINATION_LOG, identify patterns
- Update POOL_MEMORY with new patterns/decisions
- Update SYSTEM_MAP if structure changed

### Monthly
- Full documentation review
- Archive old logs
- Update WORKFLOWS with new practices
- Prune outdated information

## Related Commands

- `tend` - Check what needs recording
- `culture` - Development work to record
- `filter` - Issues to record







