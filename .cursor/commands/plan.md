# ● PLAN | Design Implementation

## Ω Goal
Design approach before coding. Prevent rework through upfront planning.

## → Protocol

1. **Understand**
   - Read user request fully
   - Identify affected systems (backend/frontend/data)
   - Check existing patterns in similar code

2. **Explore**
   - Search codebase for related files
   - Read current implementations
   - Note conventions to follow

3. **Design**
   - List files to create/modify
   - Define data flow changes
   - Identify edge cases
   - Estimate scope (small/medium/large)

4. **Validate**
   - Confirm approach with user if scope > small
   - Check for conflicts with existing code
   - Verify schema compatibility

## Δ Output Format

```
●PLAN: [feature name]

Ψ Understanding:
- [what the feature does]
- [why it's needed]

→ Files:
- CREATE: [new files]
- MODIFY: [existing files]

Γ Approach:
1. [step]
2. [step]

⊕ Dependencies:
- [any blockers or prerequisites]

Ω Ready: [yes/no - awaiting confirmation]
```

## Π Checklist
- [ ] Read existing similar code
- [ ] Identified all affected files
- [ ] Checked data schema impact
- [ ] Considered error cases
- [ ] Validated with user (if large)
