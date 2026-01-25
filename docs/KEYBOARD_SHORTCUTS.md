# Memory Pool Keyboard Shortcuts

Complete reference of all keyboard shortcuts in the Synthesis Pool interface.

---

## Navigation (WASD)

| Key | Action | Context |
|-----|--------|---------|
| **W** | Water view (3D pool) | Global |
| **A** | Atlas view (dashboard) | Global |
| **S** | Scroll view (layered depth) | Global |
| **D** | Depth view (text fragments) | Global |
| **Esc** | Return to Atlas / close modal | Global |

---

## Actions

| Key | Action | Context |
|-----|--------|---------|
| **/** | Enter search/oracle mode | Most views |
| **?** | Toggle shortcuts guide | Global |
| **R** | Refresh data | Water view |
| **C** | Toggle currents | Water view |

---

## Depth View

| Key | Action | Context |
|-----|--------|---------|
| **Arrow Up** | Scroll pool up (50px) | Depth view |
| **Arrow Down** | Scroll pool down (50px) | Depth view |
| **Arrow Left** | Scroll pool left (50px) | Depth view |
| **Arrow Right** | Scroll pool right (50px) | Depth view |
| **Shift + Arrow** | Fast scroll (200px) | Depth view |
| **/** | Activate oracle mode | Depth view |
| **Esc** | Close oracle / deselect | Depth view |

---

## Water View

| Key | Action | Context |
|-----|--------|---------|
| **C** | Toggle water currents | Water view |
| **R** | Refresh pool data | Water view |
| **Arrow Up** | Decrease pool depth | Water view |
| **Arrow Down** | Increase pool depth | Water view |

---

## Scroll View

| Key | Action | Context |
|-----|--------|---------|
| **/** | Activate search | Scroll view |
| **Esc** | Close search/detail panel | Scroll view |

---

## Chat Input

| Key | Action | Context |
|-----|--------|---------|
| **Enter** | Submit message | Chat input |
| **Shift + Enter** | New line | Chat input |
| **Arrow Up/Down** | Navigate suggestions | Suggestions open |
| **Tab** | Select suggestion | Suggestions open |
| **Esc** | Close suggestions | Suggestions open |

---

## Modals & Dialogs

| Key | Action | Context |
|-----|--------|---------|
| **Esc** | Close modal/dialog | Any modal |
| **?** | Close shortcuts guide | Shortcuts modal |
| **Enter** | Confirm action | Focused button |

---

## Easter Eggs

| Key | Action |
|-----|--------|
| **Ctrl+Shift+D** | Toggle "dive" cursor mode |
| **Ctrl+Shift+A** | Toggle "ancient" cursor mode |
| Type **"matrix"** | Activate matrix rain effect |
| Type **"void"** | Trigger pool whisper |
| Type **"pool"** | Unlock pool-whisper secret |
| Type **"help"** | Unlock help-seeker secret |
| **Konami Code** | ↑↑↓↓←→←→BA - unlocks secret |

---

## File Locations

| Component | Shortcuts |
|-----------|-----------|
| `ViewSwitcher.svelte` | W, A, S, D, Esc |
| `views.svelte.ts` | WASD, Konami, patterns |
| `ShortcutsGuide.svelte` | ?, Esc |
| `DepthView.svelte` | Arrows, /, Esc |
| `WaterView.svelte` | C, R, Arrows |
| `ScrollView.svelte` | /, Esc |
| `ChatInput.svelte` | Enter, Shift+Enter, Tab |
| `EasterEggs.svelte` | Ctrl+Shift combos, patterns |
