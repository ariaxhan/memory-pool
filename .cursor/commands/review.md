# ● REVIEW | Validate Changes

## Ω Goal
Ensure code quality and project consistency before commit.

## → Protocol

1. **Diff Check**
   - Review all changed files
   - Verify intentional changes only
   - Check for debug artifacts

2. **Style Check**
   - Design tokens used (no raw values)
   - Svelte 5 patterns followed
   - Form elements styled
   - No emojis in UI

3. **Type Check**
   ```bash
   cd frontend && npm run check
   ```

4. **Integration Check**
   - API endpoints work
   - Frontend renders correctly
   - Data persists properly

5. **Documentation**
   - Update relevant docs if schema changed
   - Add comments for non-obvious logic
   - Update CLAUDE.md if patterns changed

## Π Checklist

### Code Quality
- [ ] No `console.log` statements left
- [ ] No commented-out code
- [ ] No TODO comments without issue ref
- [ ] Error handling present

### Svelte 5
- [ ] `$state`, `$derived`, `$props` used correctly
- [ ] `onclick` not `on:click`
- [ ] Scoped styles present
- [ ] Design tokens used

### Data
- [ ] CSV operations handle empty data
- [ ] Schema changes documented
- [ ] Validation in place

### Security
- [ ] No hardcoded secrets
- [ ] User input sanitized
- [ ] No exposed file paths

## Δ Output Format

```
●REVIEW: [scope]

→ Files Reviewed:
- [file]: [status: ok|issue]

Π Issues Found:
- [issue description]

⊕ Fixes Applied:
- [what was fixed]

Ω Ready to Commit: [yes/no]
```
