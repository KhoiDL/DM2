"""
build_frontend.py
=================
Reads src.html (clean source — has Supabase adapter already baked in)
and applies runtime patches, writing the result to frontend/index.html.

What src.html already contains (do NOT re-inject):
  - Supabase CDN script tag
  - Auth modal HTML
  - Supabase adapter JS (auth, CRUD, goals, notes)
  - Profile modal HTML
  - handleProfilePillClick / updateAuthUI helpers

What this script adds on top:
  1. Mobile-responsive CSS for iPhone
  2. Status constraint auto-fix (maps UI statuses to DB-allowed values)
  3. Viewport meta update (allow pinch-zoom)

Usage:
  python build_frontend.py
  Then: cd frontend && node ./node_modules/vite/bin/vite.js --no-open
"""

SUPABASE_URL = "https://fxxbzsuradbzkucuxoiu.supabase.co"
SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImZ4eGJ6c3VyYWRiemt1Y3V4b2l1Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTI3NjMwNzQsImV4cCI6MjEwODMzOTA3NH0.WYV0t1gFH140aebGPb9y-QyIJV7uYMoYebLKwBIAa1g"
# Optional: set your app-level Google OAuth Client ID here for in-page popup OAuth.
# If left empty, the app uses Supabase Google OAuth directly.
GOOGLE_CLIENT_ID = "596965869620-germ7fhdc5d736mj4117jbugpqvbnj9t.apps.googleusercontent.com"

# ─── Read source ───────────────────────────────────────────────────────────────
with open('src.html', 'r', encoding='utf-8') as f:
    html = f.read()

# Inject app-level Google OAuth Client ID if configured
html = html.replace('__GOOGLE_CLIENT_ID__', GOOGLE_CLIENT_ID)

# ─── Patch 1: Viewport — allow pinch-zoom on iPhone ───────────────────────────
html = html.replace(
    'content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no"',
    'content="width=device-width, initial-scale=1.0, maximum-scale=5.0, viewport-fit=cover"'
)

# ─── Patch 2: Mobile-responsive CSS for iPhone ────────────────────────────────
# Only inject if not already present
MOBILE_CSS_MARKER = 'IPHONE / MOBILE COMPREHENSIVE'
if MOBILE_CSS_MARKER not in html:
    mobile_css = '''
<style>
/* ═══════════════════════════════════════════════════════════════
   IPHONE / MOBILE COMPREHENSIVE RESPONSIVE STYLES
   Covers: header, kanban, matrix, projects, goals, notes, modals
   ═══════════════════════════════════════════════════════════════ */
@media (max-width: 768px) {
  /* ── Safe-area-aware header ── */
  .app-header {
    padding-top: max(12px, env(safe-area-inset-top));
    padding-left: max(12px, env(safe-area-inset-left));
    padding-right: max(12px, env(safe-area-inset-right));
    padding-bottom: 10px;
    gap: 10px;
  }
  .main-container {
    padding: 12px max(12px, env(safe-area-inset-right))
             calc(86px + env(safe-area-inset-bottom))
             max(12px, env(safe-area-inset-left));
  }
  .brand-title  { font-size: 17px; }
  .brand-tag    { display: none; }
  .header-actions { gap: 6px; }

  /* ── Search ── */
  .search-box           { width: 100px; flex-shrink: 1; }
  .search-box:focus-within { width: 140px; }
  .search-input         { font-size: 16px !important; }

  /* ── User pill: avatar only ── */
  .user-profile-pill    { padding: 0 6px; height: 36px; gap: 0; }
  .user-email-text      { display: none !important; }

  /* ── Action buttons ── */
  .btn-archive-header   { padding: 0 10px; height: 36px; }
  .btn-archive-header span:not(.tab-badge) { display: none; }
  .btn-primary          { height: 36px; padding: 0 12px; font-size: 12.5px; }

  /* ── Navigation tabs ── */
  .nav-segmented-control { flex-direction: column; gap: 8px; width: 100%; }
  .segmented-tabs {
    display: flex; overflow-x: auto; -webkit-overflow-scrolling: touch;
    scrollbar-width: none; gap: 4px; padding: 4px; width: 100%;
  }
  .segmented-tabs::-webkit-scrollbar { display: none; }
  .tab-btn { flex-shrink: 0; padding: 7px 12px; font-size: 12px; white-space: nowrap; }

  /* ── Filter bar ── */
  .filter-bar {
    overflow-x: auto; -webkit-overflow-scrolling: touch;
    scrollbar-width: none; flex-wrap: nowrap; width: 100%;
  }
  .filter-bar::-webkit-scrollbar { display: none; }
  .filter-label { display: none; }
  .filter-select { font-size: 13px; height: 32px; }

  /* ── 1. Kanban: horizontal swipe ── */
  .kanban-grid {
    display: flex !important; flex-direction: row !important;
    overflow-x: auto !important; -webkit-overflow-scrolling: touch !important;
    scroll-snap-type: x mandatory !important;
    gap: 12px !important; padding: 4px 12px 20px !important; margin: 0 -12px !important;
  }
  .kanban-grid::-webkit-scrollbar { height: 4px; }
  .kanban-grid::-webkit-scrollbar-thumb { background: rgba(0,0,0,.15); border-radius: 9999px; }
  .kanban-col {
    flex: 0 0 82vw !important; max-width: 320px !important;
    min-height: 440px !important; scroll-snap-align: center !important;
  }

  /* ── 2. Eisenhower Matrix: single column ── */
  .matrix-header-info { flex-direction: column !important; gap: 10px !important; }
  .matrix-header-info button { width: 100% !important; justify-content: center !important; }
  .matrix-grid { grid-template-columns: 1fr !important; gap: 14px !important; }
  .quadrant-tasks { max-height: 300px !important; }

  /* ── 3. Projects: 2-col summary, 1-col cards ── */
  .projects-summary-header { grid-template-columns: repeat(2, 1fr) !important; gap: 10px !important; }
  .projects-grid { grid-template-columns: 1fr !important; gap: 14px !important; }

  /* ── 4. Yearly Goals ── */
  .goals-hero { flex-direction: column !important; padding: 22px 18px !important; gap: 18px !important; }
  .goals-hero-stats { display: grid !important; grid-template-columns: repeat(2, 1fr) !important; gap: 12px !important; }
  .goals-hero-actions { width: 100% !important; align-items: stretch !important; }
  .btn-goals-add { width: 100% !important; justify-content: center !important; height: 44px !important; }
  .goals-category-bar { overflow-x: auto !important; flex-wrap: nowrap !important; }
  .goals-grid { grid-template-columns: 1fr !important; gap: 14px !important; }

  /* ── 5. Notes: stacked layout ── */
  .notes-app { grid-template-columns: 1fr !important; min-height: auto !important; }
  .notes-rail { max-height: 38vh !important; border-right: none !important; border-bottom: 1px solid var(--border-subtle) !important; }
  .notes-title { font-size: 22px !important; padding: 14px 16px 4px !important; }
  .notes-body  { padding: 8px 16px 36px !important; font-size: 15px !important; }

  /* ── 6. Modals: iOS bottom-sheet (iPhone 17 402x874 optimized) ── */
  .modal-overlay { align-items: flex-end !important; padding: 0 !important; }
  .modal-sheet, .modal-sheet-wide {
    max-width: 100% !important; width: 100% !important;
    max-height: 92dvh !important; max-height: 92vh !important;
    border-radius: 24px 24px 0 0 !important;
    overflow: hidden !important;
  }
  .modal-header { padding: 14px 18px !important; gap: 8px !important; }
  .modal-title  { font-size: 17px !important; }
  .modal-body   {
    padding: 14px 16px 20px !important;
    max-height: calc(92dvh - 134px) !important;
    overflow-y: auto !important;
    -webkit-overflow-scrolling: touch !important;
  }
  .modal-footer {
    padding: 12px 16px calc(14px + env(safe-area-inset-bottom)) !important;
    flex-wrap: wrap !important;
    gap: 8px !important;
  }
  .modal-footer > div {
    flex: 1 1 auto !important;
    display: flex !important;
    gap: 8px !important;
  }
  .modal-footer > div button { flex: 1 !important; justify-content: center !important; }
  .form-row     { grid-template-columns: 1fr !important; gap: 12px !important; }
  .form-input, .form-select, .form-textarea {
    width: 100% !important; max-width: 100% !important;
    box-sizing: border-box !important; min-height: 44px !important;
  }
  .rte-toolbar { flex-wrap: wrap !important; gap: 4px !important; padding: 6px 8px !important; }
  .rte-btn { min-width: 34px !important; min-height: 34px !important; }
  .rte-editor { min-height: 110px !important; font-size: 16px !important; }
  .dep-chips-wrap { min-height: 44px !important; padding: 6px 10px !important; }
  #depsSearchInput { font-size: 16px !important; min-height: 30px !important; }

  /* ── 7. All Tasks View: Compact 2-side row on iPhone ── */
  #view-list .list-wrapper { border-radius: 16px !important; overflow: hidden !important; }
  #view-list .table-responsive { overflow-x: visible !important; }
  #view-list .apple-table,
  #view-list .apple-table tbody { display: block !important; width: 100% !important; }
  #view-list .apple-table thead { display: none !important; }
  #view-list .apple-table tr {
    display: flex !important;
    flex-wrap: nowrap !important;
    align-items: center !important;
    justify-content: space-between !important;
    gap: 6px !important;
    padding: 12px 14px !important;
    border-bottom: 1px solid var(--border-subtle) !important;
    width: 100% !important;
    box-sizing: border-box !important;
  }
  #view-list .apple-table td {
    display: inline-flex !important;
    align-items: center !important;
    padding: 0 !important;
    border: none !important;
    width: auto !important;
    flex-shrink: 0 !important;
  }
  #view-list .apple-table td:first-child {
    display: block !important;
    flex: 1 1 auto !important;
    min-width: 0 !important;
    font-size: 14px !important;
    line-height: 1.35 !important;
    padding-right: 4px !important;
  }
  /* Hide description/images line and Status & Due Date columns on mobile */
  #view-list .apple-table td:first-child > div:nth-child(2),
  #view-list .apple-table td:nth-child(4),
  #view-list .apple-table td:nth-child(5) {
    display: none !important;
  }
  #view-list .apple-table td:nth-child(2) { margin-left: auto !important; }
  #view-list .apple-table td:nth-child(2) .label-tag {
    max-width: 76px !important;
    overflow: hidden !important;
    text-overflow: ellipsis !important;
    white-space: nowrap !important;
    font-size: 10px !important;
    padding: 2px 6px !important;
  }
  #view-list .apple-table td:nth-child(3) .priority-badge-sm {
    font-size: 10px !important;
    padding: 2px 6px !important;
  }
  #view-list .apple-table td:nth-child(6) .due-badge {
    font-size: 10px !important;
    padding: 2px 7px !important;
    white-space: nowrap !important;
  }
  #view-list .apple-table td[colspan="6"] {
    display: block !important;
    width: 100% !important;
    flex: 1 1 100% !important;
    padding: 8px 12px !important;
    border-radius: 10px !important;
  }

  /* ── Prevent iOS auto-zoom on inputs ── */
  .form-input, .form-textarea, .form-select,
  .notes-rail-search input, .search-input { font-size: 16px !important; }

  /* ── 44px minimum touch targets ── */
  .btn-primary, .btn-secondary, .btn-danger, .btn-restore,
  .modal-close-btn, .cycle-btn, .dow-btn { min-height: 44px !important; }

  /* ── Toast notifications (above mobile bottom nav) ── */
  .toast-container { bottom: calc(74px + env(safe-area-inset-bottom)) !important; left: 14px !important; right: 14px !important; }

  /* ── Archived items ── */
  .archived-item { flex-direction: column !important; gap: 10px !important; }
  .archived-actions { width: 100% !important; justify-content: flex-end !important; }
}

/* ── Extra-small phones (iPhone SE) ── */
@media (max-width: 380px) {
  .brand-title { font-size: 15px; }
  .search-box  { width: 80px; }
  .search-box:focus-within { width: 120px; }
  .kanban-col  { flex: 0 0 88vw !important; }
  .tab-btn     { padding: 6px 9px; font-size: 11px; }
}
</style>
'''
    html = html.replace('</head>', mobile_css + '\n</head>')
    print('✓ Mobile CSS injected')
else:
    print('✓ Mobile CSS already present — skipped')

# ─── Patch 3: Status constraint auto-fix ──────────────────────────────────────
# The tasks table constraint only allows: Pending | Inprogress | Done
# UI uses: To do | Inprogress | Late | ReadytoDeploy | Done
# Fix: on save, try with original status; if constraint fires, remap.
STATUS_FIX_MARKER = 'mapToConstraintStatus'
if STATUS_FIX_MARKER not in html:
    old_upsert = "const { error } = await sb.from('tasks').upsert(payload, { onConflict: 'id' });\n          if (error) throw error;"
    new_upsert = """\
// Auto-remap if DB check constraint tasks_status_check fires
          const mapToConstraintStatus = s =>
            s === 'Done' ? 'Done' : (s === 'To do' || s === 'Pending') ? 'Pending' : 'Inprogress';
          let { error } = await sb.from('tasks').upsert(payload, { onConflict: 'id' });
          if (error && (error.message || '').includes('tasks_status_check')) {
            const retryPayload = { ...payload, status: mapToConstraintStatus(taskData.Status) };
            ({ error } = await sb.from('tasks').upsert(retryPayload, { onConflict: 'id' }));
          }
          if (error) throw error;"""
    if old_upsert in html:
        html = html.replace(old_upsert, new_upsert)
        print('✓ Status constraint fix injected')
    else:
        print('⚠ Status constraint patch target not found — skipped')
else:
    print('✓ Status constraint fix already present — skipped')

# ─── Patch 4: Status round-trip fix (Pending → "To do" on load) ───────────────
old_status_load = "Status: row.status || 'To do',"
new_status_load = "Status: (row.status === 'Pending' ? 'To do' : (row.status || 'To do')),"
if STATUS_FIX_MARKER not in html and old_status_load in html:
    html = html.replace(old_status_load, new_status_load)
    print('✓ Status load mapping injected')
elif old_status_load not in html:
    print('✓ Status load mapping already patched — skipped')

# ─── Write output ─────────────────────────────────────────────────────────────
with open('frontend/index.html', 'w', encoding='utf-8') as f:
    f.write(html)

print(f'\n✅ Done — frontend/index.html written ({len(html.splitlines()):,} lines)')
print('   Run: cd frontend && node ./node_modules/vite/bin/vite.js --no-open')
