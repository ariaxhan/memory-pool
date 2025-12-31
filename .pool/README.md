# .pool/ — Governance Documentation

This directory contains all governance documentation for the Synthesis Pool system.

## Quick Reference

### For Daily Use
- **PATHWAYS.md** - Operations reference (feed, observe, harvest, etc.)
- **WORKFLOWS.md** - Common workflows and procedures

### For Development
- **SUBSTRATE.md** - Current architecture and codebase state
- **SYSTEM_MAP.md** - Full stack overview with diagrams
- **CULTURE_LOG.md** - Development activity log

### For Troubleshooting
- **CONTAMINATION_LOG.md** - Known issues and resolutions
- **MEMBRANE.md** - Data schemas and contracts

### For Context
- **POOL_MEMORY.md** - Architectural decisions and patterns

## File Descriptions

### SUBSTRATE.md
**Purpose:** Document current architecture and system state

**Contains:**
- Backend structure and files
- Frontend structure and components
- Data layer organization
- Dependencies
- Health status
- Running state

**Update when:**
- Adding new files
- Changing architecture
- Updating dependencies
- System state changes

---

### MEMBRANE.md
**Purpose:** Define data schemas and contracts

**Contains:**
- CSV format specifications
- Field definitions and types
- API data contracts
- Validation rules
- Import/export formats
- Data integrity constraints

**Update when:**
- Adding/removing fields
- Changing data types
- Modifying validation
- API contract changes

---

### PATHWAYS.md
**Purpose:** Reference guide for all operations

**Contains:**
- Core operations (feed, observe, harvest, query, visualize, export)
- Usage methods (frontend, backend, CLI)
- Startup procedures
- Common workflows
- Troubleshooting

**Update when:**
- Adding new operations
- Changing procedures
- New features added
- Workflows change

---

### SYSTEM_MAP.md
**Purpose:** Full stack overview and integration

**Contains:**
- Architecture diagrams
- File organization
- Data flow diagrams
- Integration points
- Dependencies
- Communication patterns
- State management

**Update when:**
- Architecture changes
- New integration points
- Data flow changes
- Adding dependencies

---

### WORKFLOWS.md
**Purpose:** Common operational workflows

**Contains:**
- Daily workflows (startup, review, shutdown)
- Data entry workflows
- Synthesis workflows
- Analysis workflows
- Maintenance workflows
- Development workflows
- Export workflows

**Update when:**
- New workflows established
- Processes improved
- Best practices identified

---

### CULTURE_LOG.md
**Purpose:** Track development activity

**Contains:**
- Active development
- Completed features
- Session summaries
- Next session goals
- Future enhancements

**Update when:**
- Starting new feature
- Completing feature
- End of work session
- Changing direction

---

### CONTAMINATION_LOG.md
**Purpose:** Track issues and resolutions

**Contains:**
- Active issues
- Resolved issues
- Prevention strategies
- Recurring patterns

**Update when:**
- Bug discovered
- Issue resolved
- Workaround applied
- Pattern identified

---

### POOL_MEMORY.md
**Purpose:** Persistent context and decisions

**Contains:**
- Architectural decisions
- Established patterns
- Important context
- Future considerations

**Update when:**
- Making architectural decision
- Establishing pattern
- Choosing convention
- Important context emerges

---

## Maintenance Schedule

### Daily
- Update CULTURE_LOG with work done
- Note issues in CONTAMINATION_LOG
- Quick session summary

### Weekly
- Review CULTURE_LOG, archive completed
- Review CONTAMINATION_LOG, identify patterns
- Update POOL_MEMORY with new patterns
- Update SYSTEM_MAP if structure changed

### Monthly
- Full documentation review
- Archive old logs
- Update WORKFLOWS with new practices
- Prune outdated information

### As Needed
- SUBSTRATE when architecture changes
- MEMBRANE when schema changes
- PATHWAYS when operations change

## Related: .cursor/commands/

The `.cursor/commands/` directory contains operational commands:
- `tend.md` - System health check
- `feed.md` - Add memory matter
- `culture.md` - Develop features
- `filter.md` - Fix issues
- `harvest.md` - Create synthesis
- `surface.md` - Frontend operations
- `sync.md` - Align layers
- `record.md` - Document state

These commands reference the governance docs in this directory.

## Philosophy

This documentation is **living** - it should evolve with the system.

**Principles:**
- Document decisions, not just facts
- Capture context, not just code
- Record learnings, not just solutions
- Maintain continuity across sessions
- Enable future self to understand past self

**Anti-patterns:**
- Outdated documentation (worse than none)
- Over-documentation (signal-to-noise)
- Documentation as afterthought
- Assuming you'll remember later

## Getting Started

**New to the project?** Read in this order:
1. SYSTEM_MAP.md - Understand architecture
2. PATHWAYS.md - Learn operations
3. WORKFLOWS.md - See common tasks
4. SUBSTRATE.md - Current state
5. POOL_MEMORY.md - Why things are this way

**Working on a feature?**
1. Document in CULTURE_LOG.md
2. Update relevant docs as you go
3. Record completion in CULTURE_LOG.md

**Hit an issue?**
1. Document in CONTAMINATION_LOG.md
2. Fix and record resolution
3. Update prevention strategies

**Made a decision?**
1. Document in POOL_MEMORY.md
2. Include context and rationale
3. Note implications

## Last Updated
2025-12-29 - Initial governance system


