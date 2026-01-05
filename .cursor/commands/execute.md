# ● EXECUTE | Build Features

## Ω Goal
Implement planned features following project conventions.

## → Protocol

1. **Setup**
   - Ensure plan exists (run /plan if not)
   - Verify dependencies available
   - Check current branch state

2. **Build**
   - Follow planned file order
   - Match existing code patterns
   - Use design tokens (no raw colors)
   - Svelte 5 runes (`$state`, `$derived`, `$props`)
   - Style all form elements

3. **Integrate**
   - Connect to API client
   - Wire up stores
   - Add to routes if needed

4. **Verify**
   - `npm run check` (frontend types)
   - Test in browser
   - Check console for errors

## Π Rules

### Backend
- Pydantic models for validation
- pandas for CSV ops
- Document new endpoints in API README

### Frontend
- `onclick` not `on:click`
- Scoped `<style>` tags always
- Design tokens from app.css
- No emojis in UI

### Data
- Update schema if adding fields
- Validate CSV format
- Test with empty and populated data

## Δ Output Format

```
●EXEC: [feature name]

→ Progress:
- [x] [completed step]
- [ ] [pending step]

Γ Files Changed:
- [file]: [what changed]

⊕ Blockers:
- [any issues encountered]

Ω Status: [in_progress|complete|blocked]
```
