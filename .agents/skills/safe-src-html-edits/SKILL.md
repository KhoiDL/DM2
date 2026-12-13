---
name: safe-src-html-edits
description: Mandatory safety rules and verification steps when editing src.html and building frontend/index.html in DM2. Use before and after any edit to src.html.
---

# Safe Editing & Verification for DM2 (`src.html`)

`src.html` is a single-file 15,000+ line HTML/CSS/JS application. Broad or imprecise `edit_file` replacements can accidentally truncate adjacent methods or leave unclosed template literals, breaking `DailyApp` initialization.

## Mandatory Rules Before Editing `src.html`
1. **Always read the exact target lines first** with `read_file` before calling `edit_file`.
2. **Use unique, tight `Target` blocks** that include the full enclosing method/block boundaries — never match generic lines like `}` or `<div class="...">` alone.
3. **Never edit `frontend/index.html` directly** — always edit `src.html` and run `python build_frontend.py`.

## Mandatory Verification After Every Build
After running `python build_frontend.py`, **always** run the Node VM smoke test to verify:
1. Every `<script>` block in `frontend/index.html` passes `node --check` (no syntax errors or unclosed backticks).
2. `DOMContentLoaded` initializes `window.app = new DailyApp()` with zero runtime errors.
3. All critical UI entrypoints exist as functions on `app`:
   - `switchView`
   - `handleHeaderPrimary`
   - `openCreateModal`
   - `openEditModal`
   - `closeModal`
   - `saveFormDraft`
   - `openP2ProjectModal`
   - `openProfileModal`
   - `closeProfileModal`
   - `applyFilters`
   - `toggleDarkMode`
   - `toggleSidebar`
   - `renderAll`
   - `initNoteEditorExtras`

## Quick Verification Command
```powershell
cd "c:\Users\Khoi Nguyen\Coding\DM 2"
python build_frontend.py; if ($LASTEXITCODE -eq 0) { node -e "
const fs = require('fs'), vm = require('vm');
const html = fs.readFileSync('frontend/index.html', 'utf8');
const scripts = [...html.matchAll(/<script(?:\s+[^>]*)?>([\s\S]*?)<\/script>/g)].map(m => m[1]).filter(s => s.trim());
const mkEl = (id) => ({ id, style: {}, dataset: {}, classList: { add(){}, remove(){}, toggle(){}, contains(){return false;} }, addEventListener(){}, removeEventListener(){}, appendChild(){}, insertBefore(){}, querySelector(){ return null; }, querySelectorAll(){ return []; }, getBoundingClientRect(){ return {top:0,left:0,right:100,bottom:30,width:100,height:30}; }, innerHTML: '', textContent: '', value: '', checked: false, focus(){}, setCustomValidity(){}, options: [] });
const listeners = {}, q = String.fromCharCode(34);
const sandbox = { console, setTimeout, clearTimeout, setInterval, clearInterval, Math, Date, JSON, Array, Object, Set, Map, RegExp, String, Number, Boolean, Error, Promise, localStorage: { getItem: () => null, setItem(){}, removeItem(){} }, sessionStorage: { getItem: () => null, setItem(){}, removeItem(){} }, document: { getElementById: (id) => (html.includes('id=' + q + id + q) ? mkEl(id) : null), querySelector: () => mkEl('qs'), querySelectorAll: () => [], createElement: () => mkEl('ce'), addEventListener(){}, body: mkEl('body') }, supabase: { createClient: () => ({ auth: { getSession: async () => ({data:{session:null}}), onAuthStateChange(){} }, from: () => ({ select: () => ({ eq: () => ({ order: async () => ({data:[], error:null}) }) }) }) }) }, requestAnimationFrame: (fn) => fn() };
sandbox.window = sandbox; sandbox.window.addEventListener = (ev, fn) => { (listeners[ev] = listeners[ev]||[]).push(fn); };
vm.createContext(sandbox);
scripts.forEach((s, i) => vm.runInContext(s, sandbox, { filename: 'script_' + i }));
(listeners['DOMContentLoaded']||[]).forEach(fn => fn());
const required = ['switchView','handleHeaderPrimary','openCreateModal','openEditModal','closeModal','saveFormDraft','openP2ProjectModal','openProfileModal','closeProfileModal','applyFilters','toggleDarkMode','toggleSidebar','renderAll','initNoteEditorExtras'];
for (const m of required) { if (typeof sandbox.app[m] !== 'function') throw new Error('Missing method: ' + m); }
console.log('ALL_CRITICAL_METHODS_OK');
" }
```
