#!/usr/bin/env python3
"""
DM2 Feature Patch: Left Sidebar + Projects view
Applies all edits to src.html in one shot.
"""
import re

src = 'src.html'
content = open(src, 'r', encoding='utf-8').read()
# Normalize to LF
content = content.replace('\r\n', '\n').replace('\r', '\n')

def replace_once(text, old, new, label):
    if old not in text:
        raise ValueError(f'PATCH FAILED [{label}]: target not found')
    return text.replace(old, new, 1)

# ═══════════════════════════════════════════════════════════════════════════
# PATCH 1: Add sidebar + project CSS (insert before .main-container)
# ═══════════════════════════════════════════════════════════════════════════
SIDEBAR_CSS = """
    /* ─────────────────────────────────────────────────────────────────────
       LEFT SIDEBAR NAVIGATION
       ───────────────────────────────────────────────────────────────────── */
    :root {
      --sidebar-width: 220px;
      --sidebar-collapsed: 0px;
    }

    body {
      display: flex;
      flex-direction: row;
      overflow: hidden;
      height: 100vh;
    }

    #app-sidebar {
      width: var(--sidebar-width);
      flex-shrink: 0;
      background: var(--bg-surface);
      border-right: 1px solid var(--border-subtle);
      display: flex;
      flex-direction: column;
      height: 100vh;
      position: fixed;
      left: 0; top: 0;
      z-index: 200;
      overflow-y: auto;
      overflow-x: hidden;
      transition: transform 0.28s var(--ease-apple);
    }

    #app-sidebar .sidebar-brand {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 18px 16px 14px;
      border-bottom: 1px solid var(--border-subtle);
    }

    #app-sidebar .sidebar-brand .brand-logo {
      font-size: 15px;
      font-weight: 800;
      background: var(--pantone-classic-blue);
      color: #fff;
      border-radius: 8px;
      width: 32px; height: 32px;
      display: flex; align-items: center; justify-content: center;
      flex-shrink: 0;
    }

    #app-sidebar .sidebar-brand-name {
      font-size: 14px;
      font-weight: 700;
      color: var(--text-primary);
      white-space: nowrap;
    }

    .sidebar-section-label {
      font-size: 10px;
      font-weight: 700;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--text-tertiary);
      padding: 14px 16px 4px;
    }

    .sidebar-nav-item {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 8px 16px;
      margin: 1px 8px;
      border-radius: 8px;
      cursor: pointer;
      font-size: 13px;
      font-weight: 500;
      color: var(--text-secondary);
      border: none;
      background: none;
      width: calc(100% - 16px);
      text-align: left;
      transition: background 0.15s, color 0.15s;
      white-space: nowrap;
      position: relative;
    }

    .sidebar-nav-item:hover {
      background: var(--bg-hover);
      color: var(--text-primary);
    }

    .sidebar-nav-item.active {
      background: rgba(0, 113, 227, 0.10);
      color: var(--pantone-classic-blue);
      font-weight: 600;
    }

    .sidebar-nav-item svg {
      flex-shrink: 0;
      opacity: 0.75;
    }

    .sidebar-nav-item.active svg {
      opacity: 1;
    }

    .sidebar-badge {
      margin-left: auto;
      font-size: 10px;
      font-weight: 700;
      background: var(--bg-hover);
      color: var(--text-tertiary);
      border-radius: 99px;
      padding: 1px 6px;
      min-width: 18px;
      text-align: center;
    }

    .sidebar-nav-item.active .sidebar-badge {
      background: rgba(0, 113, 227, 0.15);
      color: var(--pantone-classic-blue);
    }

    .sidebar-bottom {
      margin-top: auto;
      padding: 12px 8px;
      border-top: 1px solid var(--border-subtle);
    }

    .sidebar-profile-btn {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 8px 10px;
      border-radius: 10px;
      cursor: pointer;
      width: 100%;
      border: none;
      background: none;
      transition: background 0.15s;
    }

    .sidebar-profile-btn:hover { background: var(--bg-hover); }

    .sidebar-profile-btn .user-avatar-dot {
      flex-shrink: 0;
      width: 28px; height: 28px;
      font-size: 12px;
    }

    .sidebar-email-text {
      font-size: 12px;
      color: var(--text-secondary);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      max-width: 130px;
    }

    /* Main content shifts right to account for sidebar */
    .app-body {
      margin-left: var(--sidebar-width);
      flex: 1;
      display: flex;
      flex-direction: column;
      overflow-y: auto;
      height: 100vh;
    }

    /* Header: slim top bar (no nav tabs) */
    .app-header {
      position: sticky;
      top: 0;
      z-index: 100;
    }

    /* hide the old nav tabs row */
    .nav-segmented-control { display: none !important; }

    /* Mobile sidebar: slide-off canvas, bottom tab bar instead */
    @media (max-width: 768px) {
      #app-sidebar {
        transform: translateX(-100%);
      }
      #app-sidebar.mobile-open {
        transform: translateX(0);
      }
      .sidebar-backdrop {
        display: none;
        position: fixed; inset: 0;
        background: rgba(0,0,0,0.3);
        z-index: 199;
      }
      .sidebar-backdrop.visible { display: block; }
      .app-body {
        margin-left: 0;
      }
      .mobile-bottom-nav {
        display: flex !important;
      }
    }

    .mobile-bottom-nav {
      display: none;
      position: fixed;
      bottom: 0; left: 0; right: 0;
      background: var(--bg-surface);
      border-top: 1px solid var(--border-subtle);
      z-index: 200;
      padding: 6px 0 max(6px, env(safe-area-inset-bottom));
    }

    .mobile-bottom-nav button {
      flex: 1;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 2px;
      border: none;
      background: none;
      font-size: 10px;
      color: var(--text-tertiary);
      cursor: pointer;
      padding: 4px 2px;
      transition: color 0.15s;
    }

    .mobile-bottom-nav button.active { color: var(--pantone-classic-blue); }

    /* hamburger btn in header on mobile */
    .mobile-menu-btn {
      display: none;
    }
    @media (max-width: 768px) {
      .mobile-menu-btn { display: flex; align-items: center; justify-content: center; }
    }

    /* ─────────────────────────────────────────────────────────────────────
       PROJECTS VIEW (new P2Projects)
       ───────────────────────────────────────────────────────────────────── */
    #view-p2projects .projects-header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 20px;
    }

    #view-p2projects .projects-title {
      font-size: 22px;
      font-weight: 700;
      color: var(--text-primary);
    }

    .p2-project-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
      gap: 16px;
    }

    .p2-project-card {
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: 16px;
      padding: 20px;
      cursor: pointer;
      transition: transform 0.2s var(--ease-apple), box-shadow 0.2s;
      animation: p2CardFadeIn 0.4s var(--ease-apple) both;
      position: relative;
      overflow: hidden;
    }

    .p2-project-card:hover {
      transform: translateY(-3px);
      box-shadow: 0 8px 24px rgba(0,0,0,0.10);
    }

    .p2-project-card.status-not-started { border-left: 4px solid #939597; }
    .p2-project-card.status-in-progress { border-left: 4px solid #0071e3; }
    .p2-project-card.status-done        { border-left: 4px solid #009B77; }
    .p2-project-card.status-archived    { opacity: 0.6; border-left: 4px solid #bbb; }

    @keyframes p2CardFadeIn {
      from { opacity: 0; transform: translateY(12px); }
      to   { opacity: 1; transform: translateY(0); }
    }

    .p2-card-top {
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      margin-bottom: 10px;
    }

    .p2-card-name {
      font-size: 16px;
      font-weight: 700;
      color: var(--text-primary);
      flex: 1;
      margin-right: 8px;
    }

    .p2-status-badge {
      font-size: 10px;
      font-weight: 700;
      border-radius: 99px;
      padding: 2px 8px;
      white-space: nowrap;
    }

    .p2-status-badge.not-started { background: rgba(147,149,151,0.15); color: #666; }
    .p2-status-badge.in-progress { background: rgba(0,113,227,0.12); color: #0071e3; }
    .p2-status-badge.done        { background: rgba(0,155,119,0.12); color: #009B77; }

    .p2-card-desc {
      font-size: 12px;
      color: var(--text-secondary);
      margin-bottom: 12px;
      line-height: 1.5;
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
      overflow: hidden;
    }

    .p2-progress-bg {
      height: 5px;
      background: var(--bg-hover);
      border-radius: 99px;
      overflow: hidden;
      margin-bottom: 8px;
    }

    .p2-progress-fill {
      height: 100%;
      border-radius: 99px;
      transition: width 0.6s cubic-bezier(0.25, 0.46, 0.45, 0.94);
    }

    .p2-card-meta {
      display: flex;
      align-items: center;
      gap: 10px;
      font-size: 11px;
      color: var(--text-tertiary);
    }

    .p2-card-actions {
      display: flex;
      gap: 6px;
      margin-top: 12px;
      padding-top: 10px;
      border-top: 1px solid var(--border-subtle);
    }

    .p2-card-actions button {
      flex: 1;
      font-size: 11px;
      padding: 5px 8px;
      border-radius: 7px;
      border: 1px solid var(--border-subtle);
      background: var(--bg-hover);
      color: var(--text-secondary);
      cursor: pointer;
      transition: background 0.15s;
    }

    .p2-card-actions button:hover { background: var(--border-subtle); }
    .p2-card-actions button.primary-action {
      background: var(--pantone-classic-blue);
      color: #fff;
      border-color: transparent;
    }

    /* Project detail panel */
    #view-p2projects .p2-detail-panel {
      display: none;
    }

    #view-p2projects.detail-open .p2-detail-panel { display: block; }
    #view-p2projects.detail-open .projects-header,
    #view-p2projects.detail-open .p2-project-grid,
    #view-p2projects.detail-open .p2-archived-section { display: none; }

    .p2-detail-back {
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 13px;
      color: var(--pantone-classic-blue);
      cursor: pointer;
      border: none;
      background: none;
      padding: 0;
      margin-bottom: 16px;
      font-weight: 500;
    }

    .p2-detail-title {
      font-size: 22px;
      font-weight: 700;
      color: var(--text-primary);
      margin-bottom: 4px;
    }

    .p2-detail-desc {
      font-size: 13px;
      color: var(--text-secondary);
      margin-bottom: 20px;
    }

    .p2-task-tree {
      display: flex;
      flex-direction: column;
      gap: 4px;
    }

    .p2-task-row {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 10px 14px;
      border-radius: 10px;
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      cursor: pointer;
      transition: background 0.15s;
    }

    .p2-task-row:hover { background: var(--bg-hover); }
    .p2-task-row.is-subtask { margin-left: 24px; border-left: 2px solid var(--border-subtle); }
    .p2-task-row.is-blocked { opacity: 0.6; }

    .p2-task-row-title {
      flex: 1;
      font-size: 13px;
      font-weight: 500;
      color: var(--text-primary);
    }

    .p2-task-row.done-task .p2-task-row-title {
      text-decoration: line-through;
      color: var(--text-tertiary);
    }

    .p2-dep-badge {
      font-size: 10px;
      color: #e67e22;
      background: rgba(230, 126, 34, 0.1);
      border-radius: 6px;
      padding: 2px 6px;
      white-space: nowrap;
    }

    .p2-lock-icon {
      color: var(--text-tertiary);
      flex-shrink: 0;
    }

    .p2-add-task-row {
      display: flex;
      gap: 8px;
      margin-top: 12px;
    }

    /* Project create modal */
    #p2ProjectModal .modal-sheet {
      max-width: 480px;
    }

    /* Archived section */
    .p2-archived-section {
      margin-top: 32px;
    }

    .p2-archived-toggle {
      display: flex;
      align-items: center;
      gap: 8px;
      cursor: pointer;
      border: none;
      background: none;
      font-size: 13px;
      font-weight: 600;
      color: var(--text-secondary);
      padding: 0;
      margin-bottom: 12px;
    }

    .p2-archived-grid {
      display: none;
      grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
      gap: 10px;
    }

    .p2-archived-grid.open { display: grid; }

    /* shimmer for done project */
    @keyframes p2Shimmer {
      0%   { background-position: -200% center; }
      100% { background-position: 200% center; }
    }

    .p2-project-card.completing {
      background: linear-gradient(90deg, var(--bg-surface) 25%, rgba(0,155,119,0.08) 50%, var(--bg-surface) 75%);
      background-size: 200%;
      animation: p2Shimmer 1.5s ease forwards, p2CardFadeIn 0s;
    }

    /* Task modal: project/parent/depends fields */
    .modal-proj-dep-section {
      border-top: 1px solid var(--border-subtle);
      padding-top: 14px;
      margin-top: 2px;
    }

    /* Depends-on tag chips */
    .dep-chips-wrap {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      min-height: 32px;
      padding: 4px 6px;
      border-radius: 8px;
      border: 1px solid var(--border-subtle);
      background: var(--bg-surface);
      cursor: text;
    }

    .dep-chip {
      display: flex;
      align-items: center;
      gap: 4px;
      font-size: 11px;
      background: rgba(0,113,227,0.10);
      color: var(--pantone-classic-blue);
      border-radius: 6px;
      padding: 2px 6px;
    }

    .dep-chip button {
      border: none;
      background: none;
      color: inherit;
      cursor: pointer;
      padding: 0;
      line-height: 1;
      font-size: 13px;
    }

    /* Project dot on kanban task cards */
    .task-project-dot {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      font-size: 10px;
      color: var(--text-tertiary);
      margin-top: 4px;
    }

    .task-project-dot .dot {
      width: 7px; height: 7px;
      border-radius: 50%;
      flex-shrink: 0;
    }

"""

content = replace_once(content,
    '    /* -------------------------------------------------------------\n       MAIN CONTENT CONTAINER\n       ------------------------------------------------------------- */\n    .main-container {',
    SIDEBAR_CSS + '\n    /* -------------------------------------------------------------\n       MAIN CONTENT CONTAINER\n       ------------------------------------------------------------- */\n    .main-container {',
    'insert sidebar CSS'
)

# ═══════════════════════════════════════════════════════════════════════════
# PATCH 2: main-container: add left margin for sidebar
# ═══════════════════════════════════════════════════════════════════════════
content = replace_once(content,
    '    .main-container {\n      max-width: 1440px;\n      margin: 0 auto;\n      width: 100%;\n      padding: 24px;\n      flex: 1;\n    }',
    '    .main-container {\n      max-width: 1440px;\n      margin: 0 auto;\n      width: 100%;\n      padding: 24px;\n      flex: 1;\n    }',
    'main-container unchanged (sidebar margin handled by app-body)'
)

# ═══════════════════════════════════════════════════════════════════════════
# PATCH 3: Replace <body> open + old header with sidebar + new structure
# ═══════════════════════════════════════════════════════════════════════════
OLD_BODY_HEADER = '''<body>

  <!-- =========================================================
       APP HEADER & NAVIGATION
       ========================================================= -->
  <header class="app-header">
    <div class="header-top">
      <div class="brand-section">
        <div class="brand-logo">DM</div>
        <div>
          <h1 class="brand-title">Daily Management</h1>
        </div>
        <span class="brand-tag">⚔️</span>
      </div>

      <div class="header-actions">
        <!-- User Profile / Private Sheet Pill -->
        <div class="user-profile-pill" onclick="handleProfilePillClick()"
          title="View your private Google account & sheet profile">
          <div class="user-avatar-dot" id="userAvatarInitial">U</div>
          <span class="user-email-text" id="headerUserEmail">Loading...</span>
        </div>

        <div class="search-box">
          <svg class="search-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"
            stroke-linecap="round" stroke-linejoin="round">
            <circle cx="11" cy="11" r="8"></circle>
            <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
          </svg>
          <input type="text" id="searchInput" class="search-input" placeholder="Search tasks, notes, labels..."
            oninput="app.handleSearch(this.value)">
        </div>

        <!-- Archived Tasks Button -->
        <button class="btn-archive-header" onclick="app.openArchiveModal()" title="View hidden archived/deleted tasks">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
            stroke-linecap="round" stroke-linejoin="round">
            <polyline points="21 8 21 21 3 21 3 8"></polyline>
            <rect x="1" y="3" width="22" height="5"></rect>
            <line x1="10" y1="12" x2="14" y2="12"></line>
          </svg>
          <span>Archived</span>
          <span class="tab-badge" id="badge-archive-count">0</span>
        </button>

        <button class="btn-primary" id="headerPrimaryBtn" onclick="app.handleHeaderPrimary()">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"
            stroke-linecap="round" stroke-linejoin="round">
            <line x1="12" y1="5" x2="12" y2="19"></line>
            <line x1="5" y1="12" x2="19" y2="12"></line>
          </svg>
          <span id="headerPrimaryLabel">New Task</span>
        </button>
      </div>
    </div>'''

NEW_BODY_HEADER = '''<body>

  <!-- Sidebar backdrop (mobile) -->
  <div class="sidebar-backdrop" id="sidebarBackdrop" onclick="app.closeMobileSidebar()"></div>

  <!-- =========================================================
       LEFT SIDEBAR NAVIGATION
       ========================================================= -->
  <nav id="app-sidebar">
    <div class="sidebar-brand">
      <div class="brand-logo">DM</div>
      <span class="sidebar-brand-name">Daily Management</span>
    </div>

    <div class="sidebar-section-label">Tasks</div>

    <button class="sidebar-nav-item active" data-view="kanban" onclick="app.switchView('kanban')">
      <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <rect x="3" y="3" width="7" height="18" rx="1"></rect><rect x="14" y="3" width="7" height="10" rx="1"></rect>
      </svg>
      <span>Kanban</span>
      <span class="sidebar-badge" id="badge-kanban-count">0</span>
    </button>

    <button class="sidebar-nav-item" data-view="matrix" onclick="app.switchView('matrix')">
      <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <rect x="3" y="3" width="8" height="8" rx="1"></rect><rect x="13" y="3" width="8" height="8" rx="1"></rect>
        <rect x="3" y="13" width="8" height="8" rx="1"></rect><rect x="13" y="13" width="8" height="8" rx="1"></rect>
      </svg>
      <span>Priority Matrix</span>
      <span class="sidebar-badge" id="badge-matrix-count">0</span>
    </button>

    <button class="sidebar-nav-item" data-view="p2projects" onclick="app.switchView('p2projects')">
      <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <rect x="3" y="3" width="7" height="7" rx="1"></rect><rect x="14" y="3" width="7" height="7" rx="1"></rect>
        <rect x="3" y="14" width="7" height="7" rx="1"></rect><rect x="14" y="14" width="7" height="7" rx="1"></rect>
      </svg>
      <span>Projects</span>
      <span class="sidebar-badge" id="badge-p2projects-count">0</span>
    </button>

    <button class="sidebar-nav-item" data-view="projects" onclick="app.switchView('projects')">
      <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <path d="M20.59 13.41l-7.17 7.17a2 2 0 0 1-2.83 0L2 12V2h10l8.59 8.59a2 2 0 0 1 0 2.82z"></path>
        <line x1="7" y1="7" x2="7.01" y2="7"></line>
      </svg>
      <span>Labels</span>
      <span class="sidebar-badge" id="badge-projects-count">0</span>
    </button>

    <button class="sidebar-nav-item" data-view="list" onclick="app.switchView('list')">
      <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <line x1="8" y1="6" x2="21" y2="6"></line><line x1="8" y1="12" x2="21" y2="12"></line>
        <line x1="8" y1="18" x2="21" y2="18"></line>
        <line x1="3" y1="6" x2="3.01" y2="6"></line><line x1="3" y1="12" x2="3.01" y2="12"></line>
        <line x1="3" y1="18" x2="3.01" y2="18"></line>
      </svg>
      <span>All Tasks</span>
    </button>

    <button class="sidebar-nav-item" data-view="goals" id="tab-goals" onclick="app.switchView('goals')">
      <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <circle cx="12" cy="12" r="10"></circle><circle cx="12" cy="12" r="6"></circle><circle cx="12" cy="12" r="2"></circle>
      </svg>
      <span>Yearly Goals</span>
      <span class="sidebar-badge" id="badge-goals-count">0</span>
    </button>

    <div class="sidebar-section-label">Notes</div>

    <button class="sidebar-nav-item" data-view="notes" id="tab-notes" onclick="app.switchView('notes')">
      <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
        <polyline points="14 2 14 8 20 8"></polyline>
        <line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line>
        <polyline points="10 9 9 9 8 9"></polyline>
      </svg>
      <span>Notes</span>
      <span class="sidebar-badge" id="badge-notes-count">0</span>
    </button>

    <div class="sidebar-bottom">
      <button class="sidebar-profile-btn" onclick="handleProfilePillClick()">
        <div class="user-avatar-dot" id="userAvatarInitial">U</div>
        <div>
          <div class="sidebar-email-text" id="headerUserEmail">Loading...</div>
        </div>
      </button>
    </div>
  </nav>

  <!-- Mobile bottom tab bar -->
  <div class="mobile-bottom-nav" id="mobileBottomNav">
    <button data-view="kanban" onclick="app.switchView('kanban')">
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="18" rx="1"></rect><rect x="14" y="3" width="7" height="10" rx="1"></rect></svg>
      Kanban
    </button>
    <button data-view="matrix" onclick="app.switchView('matrix')">
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="8" height="8" rx="1"></rect><rect x="13" y="3" width="8" height="8" rx="1"></rect><rect x="3" y="13" width="8" height="8" rx="1"></rect><rect x="13" y="13" width="8" height="8" rx="1"></rect></svg>
      Matrix
    </button>
    <button data-view="p2projects" onclick="app.switchView('p2projects')">
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7" rx="1"></rect><rect x="14" y="3" width="7" height="7" rx="1"></rect><rect x="3" y="14" width="7" height="7" rx="1"></rect><rect x="14" y="14" width="7" height="7" rx="1"></rect></svg>
      Projects
    </button>
    <button data-view="goals" onclick="app.switchView('goals')">
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><circle cx="12" cy="12" r="6"></circle><circle cx="12" cy="12" r="2"></circle></svg>
      Goals
    </button>
    <button data-view="notes" onclick="app.switchView('notes')">
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline></svg>
      Notes
    </button>
  </div>

  <!-- App body wrapper (shifted right of sidebar) -->
  <div class="app-body">

  <!-- =========================================================
       APP HEADER (slim — no nav tabs)
       ========================================================= -->
  <header class="app-header">
    <div class="header-top">
      <div class="brand-section">
        <!-- Mobile hamburger -->
        <button class="mobile-menu-btn" onclick="app.openMobileSidebar()" style="border:none;background:none;cursor:pointer;padding:4px;margin-right:4px;">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><line x1="3" y1="6" x2="21" y2="6"></line><line x1="3" y1="12" x2="21" y2="12"></line><line x1="3" y1="18" x2="21" y2="18"></line></svg>
        </button>
        <div class="brand-logo" style="display:none;">DM</div>
        <div>
          <h1 class="brand-title">Daily Management</h1>
        </div>
        <span class="brand-tag">⚔️</span>
      </div>

      <div class="header-actions">
        <div class="search-box">
          <svg class="search-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"
            stroke-linecap="round" stroke-linejoin="round">
            <circle cx="11" cy="11" r="8"></circle>
            <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
          </svg>
          <input type="text" id="searchInput" class="search-input" placeholder="Search tasks, notes, labels..."
            oninput="app.handleSearch(this.value)">
        </div>

        <!-- Archived Tasks Button -->
        <button class="btn-archive-header" onclick="app.openArchiveModal()" title="View hidden archived/deleted tasks">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
            stroke-linecap="round" stroke-linejoin="round">
            <polyline points="21 8 21 21 3 21 3 8"></polyline>
            <rect x="1" y="3" width="22" height="5"></rect>
            <line x1="10" y1="12" x2="14" y2="12"></line>
          </svg>
          <span>Archived</span>
          <span class="tab-badge" id="badge-archive-count">0</span>
        </button>

        <button class="btn-primary" id="headerPrimaryBtn" onclick="app.handleHeaderPrimary()">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"
            stroke-linecap="round" stroke-linejoin="round">
            <line x1="12" y1="5" x2="12" y2="19"></line>
            <line x1="5" y1="12" x2="19" y2="12"></line>
          </svg>
          <span id="headerPrimaryLabel">New Task</span>
        </button>
      </div>
    </div>'''

content = replace_once(content, OLD_BODY_HEADER, NEW_BODY_HEADER, 'body+header replacement')

# ═══════════════════════════════════════════════════════════════════════════
# PATCH 4: Rename "Dynamic Projects" tab label to "Labels"
# ═══════════════════════════════════════════════════════════════════════════
content = content.replace('<span>Dynamic Projects</span>', '<span>Labels</span>')

# ═══════════════════════════════════════════════════════════════════════════
# PATCH 5: Wrap </main> and add new P2Projects view before closing main
# ═══════════════════════════════════════════════════════════════════════════
# Find where </main> is and wrap app-body
OLD_MAIN_END = '  </main>\n\n  <div class="rte-link-prompt" id="noteLinkPrompt">'
NEW_MAIN_END = '''    <!-- VIEW: PROJECTS (P2 - full project management) -->
    <section id="view-p2projects" class="view-panel">
      <div class="projects-header">
        <div>
          <div class="projects-title">Projects</div>
          <div style="font-size:12px;color:var(--text-secondary);margin-top:2px;">Manage your projects and track progress</div>
        </div>
        <button class="btn-primary" onclick="app.openP2ProjectModal()">
          <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="12" y1="5" x2="12" y2="19"></line><line x1="5" y1="12" x2="19" y2="12"></line></svg>
          New Project
        </button>
      </div>

      <div class="p2-project-grid" id="p2ProjectGrid"></div>

      <div class="p2-archived-section" id="p2ArchivedSection" style="display:none;">
        <button class="p2-archived-toggle" onclick="app.toggleP2Archived()">
          <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" id="p2ArchivedChevron"><polyline points="6 9 12 15 18 9"></polyline></svg>
          <span id="p2ArchivedLabel">Archived (0)</span>
        </button>
        <div class="p2-archived-grid" id="p2ArchivedGrid"></div>
      </div>

      <!-- Project detail panel (shown when a project is opened) -->
      <div class="p2-detail-panel" id="p2DetailPanel">
        <button class="p2-detail-back" onclick="app.closeP2Detail()">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><polyline points="15 18 9 12 15 6"></polyline></svg>
          Back to Projects
        </button>
        <div class="p2-detail-title" id="p2DetailTitle"></div>
        <div class="p2-detail-desc" id="p2DetailDesc"></div>

        <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:12px;">
          <div style="font-size:13px;font-weight:600;color:var(--text-primary);">Tasks</div>
          <div style="display:flex;gap:8px;">
            <button class="btn-sm" onclick="app.openP2AddTask()" style="font-size:12px;padding:5px 12px;">+ Add Task</button>
            <button class="btn-sm btn-secondary" onclick="app.openP2EditProject()" style="font-size:12px;padding:5px 12px;">Edit Project</button>
          </div>
        </div>

        <div class="p2-task-tree" id="p2TaskTree"></div>
      </div>
    </section>

  </main>

  </div><!-- end .app-body -->

  <div class="rte-link-prompt" id="noteLinkPrompt">'''

content = replace_once(content, OLD_MAIN_END, NEW_MAIN_END, 'main end + p2projects view')

# ═══════════════════════════════════════════════════════════════════════════
# PATCH 6: Add Project Create/Edit Modal HTML (before closing body)
# ═══════════════════════════════════════════════════════════════════════════
OLD_SCRIPT_TAG = '<script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2"></script>'
# (this is in <head>, so we do the modal insert before </body>)

# Find the last </body> and insert before it
OLD_BODY_END = '</body>\n\n</html>'
P2_MODAL_HTML = """
  <!-- P2 Project Create/Edit Modal -->
  <div class="modal-overlay" id="p2ProjectModal" onclick="app.handleP2ModalBackdropClick(event)">
    <div class="modal-sheet" style="max-width:480px;">
      <div class="modal-header">
        <h2 class="modal-title" id="p2ModalTitle">New Project</h2>
        <button class="modal-close-btn" onclick="app.closeP2ProjectModal()">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
            <line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line>
          </svg>
        </button>
      </div>
      <form id="p2ProjectForm" onsubmit="app.handleSaveP2Project(event)">
        <input type="hidden" id="p2ProjectId">
        <div class="modal-body">
          <div class="form-group">
            <label class="form-label">Project Name</label>
            <input type="text" id="p2ProjectName" class="form-input" placeholder="e.g., Website Redesign" required>
          </div>
          <div class="form-group">
            <label class="form-label">Description</label>
            <textarea id="p2ProjectDesc" class="form-input" rows="3" placeholder="What is this project about?" style="resize:vertical;font-family:inherit;"></textarea>
          </div>
          <div class="form-group">
            <label class="form-label">Project Color</label>
            <input type="color" id="p2ProjectColor" value="#0071e3" style="width:48px;height:36px;border-radius:8px;border:1px solid var(--border-subtle);cursor:pointer;padding:2px;">
          </div>
        </div>
        <div class="modal-footer">
          <button type="button" class="btn-danger" id="p2BtnArchive" style="display:none;" onclick="app.archiveP2Project()">Archive Project</button>
          <div style="display:flex;gap:8px;margin-left:auto;">
            <button type="button" class="btn-secondary" onclick="app.closeP2ProjectModal()">Cancel</button>
            <button type="submit" class="btn-primary">Save Project</button>
          </div>
        </div>
      </form>
    </div>
  </div>

"""

content = replace_once(content, OLD_BODY_END, P2_MODAL_HTML + OLD_BODY_END, 'p2 project modal html')

# ═══════════════════════════════════════════════════════════════════════════
# PATCH 7: Add Project/ParentTask/DependsOn fields to task modal
# ═══════════════════════════════════════════════════════════════════════════
OLD_GCAL_ROW_END = '''          <!-- Google Calendar Sync Row -->
          <div class="form-group" id="taskGcalRow" style="margin-top: 4px;">'''

NEW_GCAL_ROW_END = '''          <!-- Project / Parent Task / Depends On -->
          <div class="modal-proj-dep-section form-group">
            <div class="form-row">
              <div class="form-group">
                <label class="form-label">Project</label>
                <select id="taskProjectId" class="form-select" onchange="app.handleTaskProjectChange()">
                  <option value="">— No Project —</option>
                </select>
              </div>
              <div class="form-group">
                <label class="form-label">Parent Task (subtask of)</label>
                <select id="taskParentId" class="form-select">
                  <option value="">— None (top-level) —</option>
                </select>
              </div>
            </div>
            <div class="form-group" id="taskDepsGroup">
              <label class="form-label">Depends On <span style="font-size:10px;color:var(--text-tertiary);font-weight:400;">(within same project)</span></label>
              <div class="dep-chips-wrap" id="depsChipsWrap" onclick="document.getElementById('depsSearchInput').focus()">
                <input type="text" id="depsSearchInput" placeholder="Search tasks…" style="border:none;outline:none;background:none;font-size:12px;min-width:80px;flex:1;" oninput="app.filterDepsOptions(this.value)" onfocus="app.showDepsDropdown()" onblur="app.hideDepsDropdown()">
              </div>
              <div id="depsDropdown" style="display:none;position:absolute;z-index:1000;background:var(--bg-surface);border:1px solid var(--border-subtle);border-radius:10px;box-shadow:var(--shadow-md);max-height:160px;overflow-y:auto;width:280px;margin-top:2px;"></div>
            </div>
          </div>

          <!-- Google Calendar Sync Row -->
          <div class="form-group" id="taskGcalRow" style="margin-top: 4px;">'''

content = replace_once(content, OLD_GCAL_ROW_END, NEW_GCAL_ROW_END, 'task modal project/parent/deps fields')

# ═══════════════════════════════════════════════════════════════════════════
# PATCH 8: getTasks - add project_id, parent_task_id, depends_on to map
# ═══════════════════════════════════════════════════════════════════════════
OLD_TASKS_MAP_END = '''            RecurringLastCreated: row.recurring_last_created || ''
          }));'''

NEW_TASKS_MAP_END = '''            RecurringLastCreated: row.recurring_last_created || '',
            ProjectId: row.project_id || null,
            ParentTaskId: row.parent_task_id || null,
            DependsOn: Array.isArray(row.depends_on) ? row.depends_on : []
          }));'''

content = replace_once(content, OLD_TASKS_MAP_END, NEW_TASKS_MAP_END, 'getTasks map add project fields')

# ═══════════════════════════════════════════════════════════════════════════
# PATCH 9: saveTask - add project_id, parent_task_id, depends_on to payload
# ═══════════════════════════════════════════════════════════════════════════
OLD_SAVE_PAYLOAD_END = '''            recurring_enabled: !!taskData.RecurringEnabled,
            recurring_cycle: taskData.RecurringCycle || null,
            recurring_day: taskData.RecurringDay ? String(taskData.RecurringDay) : null,
            recurring_last_created: taskData.RecurringLastCreated || null
          };'''

NEW_SAVE_PAYLOAD_END = '''            recurring_enabled: !!taskData.RecurringEnabled,
            recurring_cycle: taskData.RecurringCycle || null,
            recurring_day: taskData.RecurringDay ? String(taskData.RecurringDay) : null,
            recurring_last_created: taskData.RecurringLastCreated || null,
            project_id: taskData.ProjectId || null,
            parent_task_id: taskData.ParentTaskId || null,
            depends_on: Array.isArray(taskData.DependsOn) ? taskData.DependsOn : []
          };'''

content = replace_once(content, OLD_SAVE_PAYLOAD_END, NEW_SAVE_PAYLOAD_END, 'saveTask payload add project fields')

# ═══════════════════════════════════════════════════════════════════════════
# PATCH 10: Add project CRUD methods to SupabaseGasRunner (after deleteTask)
# ═══════════════════════════════════════════════════════════════════════════
OLD_AFTER_DELETE_TASK = '''      async deleteTask(taskId) {
        if (!currentAuthUser) return;
        try {
          const { error } = await sb.from('tasks')
            .delete()
            .eq('id', taskId)'''

NEW_AFTER_DELETE_TASK = '''      async deleteTask(taskId) {
        if (!currentAuthUser) return;
        try {
          const { error } = await sb.from('tasks')
            .delete()
            .eq('id', taskId)'''

# Actually insert AFTER deleteTask closes. Let's find a unique anchor after deleteTask
OLD_DELETE_TASK_CLOSE = '''      async deleteTask(taskId) {
        if (!currentAuthUser) return;
        try {
          const { error } = await sb.from('tasks')
            .delete()
            .eq('id', taskId)
            .eq('user_id', currentAuthUser.id);
          if (error) throw error;
          this._resolve({ success: true, deletedId: taskId });
        } catch (err) {
          this._reject(err);
        }
      }'''

PROJECT_CRUD_METHODS = '''      async deleteTask(taskId) {
        if (!currentAuthUser) return;
        try {
          const { error } = await sb.from('tasks')
            .delete()
            .eq('id', taskId)
            .eq('user_id', currentAuthUser.id);
          if (error) throw error;
          this._resolve({ success: true, deletedId: taskId });
        } catch (err) {
          this._reject(err);
        }
      }

      // ─── PROJECTS ───
      async getProjects() {
        if (!currentAuthUser) { this._resolve({ success: true, projects: [] }); return; }
        try {
          const { data, error } = await sb.from('projects')
            .select('*')
            .eq('user_id', currentAuthUser.id)
            .order('created_at', { ascending: false });
          if (error) throw error;
          const projects = (data || []).map(r => ({
            ID: r.id,
            Name: r.name || '',
            Description: r.description || '',
            Color: r.color || '#0071e3',
            Status: r.status || 'Not started',
            IsArchived: !!r.is_archived,
            CreatedAt: r.created_at || new Date().toISOString(),
            UpdatedAt: r.updated_at || new Date().toISOString()
          }));
          this._resolve({ success: true, projects });
        } catch (err) { this._reject(err); }
      }

      async saveProject(data) {
        if (!currentAuthUser) { this._reject(new Error('Not signed in')); return; }
        try {
          const id = data.ID || undefined;
          const payload = {
            user_id: currentAuthUser.id,
            name: data.Name || 'Untitled Project',
            description: data.Description || '',
            color: data.Color || '#0071e3',
            status: data.Status || 'Not started',
            is_archived: !!data.IsArchived,
            updated_at: new Date().toISOString()
          };
          if (id) payload.id = id;
          const { data: saved, error } = await sb.from('projects')
            .upsert(payload, { onConflict: 'id' })
            .select().single();
          if (error) throw error;
          this._resolve({ success: true, project: { ...data, ID: saved.id } });
        } catch (err) { this._reject(err); }
      }

      async archiveProject(projectId) {
        if (!currentAuthUser) return;
        try {
          const { error } = await sb.from('projects')
            .update({ is_archived: true, updated_at: new Date().toISOString() })
            .eq('id', projectId).eq('user_id', currentAuthUser.id);
          if (error) throw error;
          this._resolve({ success: true });
        } catch (err) { this._reject(err); }
      }

      async deleteProject(projectId) {
        if (!currentAuthUser) return;
        try {
          const { error } = await sb.from('projects')
            .delete().eq('id', projectId).eq('user_id', currentAuthUser.id);
          if (error) throw error;
          this._resolve({ success: true });
        } catch (err) { this._reject(err); }
      }'''

content = replace_once(content, OLD_DELETE_TASK_CLOSE, PROJECT_CRUD_METHODS, 'add project CRUD methods')

# ═══════════════════════════════════════════════════════════════════════════
# PATCH 11: _collectTaskFormData - add ProjectId, ParentTaskId, DependsOn
# ═══════════════════════════════════════════════════════════════════════════
OLD_COLLECT_END = '''          RecurringEnabled: recurringEnabled,
          RecurringCycle: recurringEnabled ? (this._recurringCycle || 'weekly') : '',
          RecurringDay: recurringEnabled ? (this._recurringDay || 1) : '',
          RecurringLastCreated: existing ? (existing.RecurringLastCreated || '') : ''
        };
      }'''

NEW_COLLECT_END = '''          RecurringEnabled: recurringEnabled,
          RecurringCycle: recurringEnabled ? (this._recurringCycle || 'weekly') : '',
          RecurringDay: recurringEnabled ? (this._recurringDay || 1) : '',
          RecurringLastCreated: existing ? (existing.RecurringLastCreated || '') : '',
          ProjectId: (document.getElementById('taskProjectId')?.value) || (existing ? existing.ProjectId : null) || null,
          ParentTaskId: (document.getElementById('taskParentId')?.value) || null,
          DependsOn: (window._currentDepsSelection || (existing ? existing.DependsOn : null)) || []
        };
      }'''

content = replace_once(content, OLD_COLLECT_END, NEW_COLLECT_END, '_collectTaskFormData add project fields')

# ═══════════════════════════════════════════════════════════════════════════
# PATCH 12: openEditModal - populate project/parent/deps fields
# ═══════════════════════════════════════════════════════════════════════════
OLD_OPEN_EDIT_END = '''        document.getElementById('btnDeleteTask').style.display = 'inline-flex';
        this.renderModalImages();
        this.updateProjectTagSuggestions();
        if (window.gcalSync) window.gcalSync.updateTaskModalUI(task.ID);
        document.getElementById('taskModal').classList.add('active');
      }'''

NEW_OPEN_EDIT_END = '''        document.getElementById('btnDeleteTask').style.display = 'inline-flex';
        this.renderModalImages();
        this.updateProjectTagSuggestions();
        if (window.gcalSync) window.gcalSync.updateTaskModalUI(task.ID);
        // Populate project/parent/depends fields
        this._populateTaskModalProjectFields(task);
        document.getElementById('taskModal').classList.add('active');
      }'''

content = replace_once(content, OLD_OPEN_EDIT_END, NEW_OPEN_EDIT_END, 'openEditModal populate project fields')

# ═══════════════════════════════════════════════════════════════════════════
# PATCH 13: openCreateModal - reset project/parent/deps fields
# ═══════════════════════════════════════════════════════════════════════════
OLD_OPEN_CREATE = '''      openCreateModal() {
        document.getElementById('modalTitle').textContent = 'New Task';
        document.getElementById('taskId').value = '';'''

NEW_OPEN_CREATE = '''      openCreateModal() {
        document.getElementById('modalTitle').textContent = 'New Task';
        document.getElementById('taskId').value = '';'''
# No change needed to function signature but we add reset at end of create modal opening
# Find where taskModal.classList.add('active') in create path
OLD_CREATE_ACTIVE = '''        document.getElementById('btnDeleteTask').style.display = 'none';
        this.updateProjectTagSuggestions();
        if (window.gcalSync) window.gcalSync.updateTaskModalUI(null);
        document.getElementById('taskModal').classList.add('active');
        document.getElementById('taskTitle').focus();
      }

      openEditModal'''

NEW_CREATE_ACTIVE = '''        document.getElementById('btnDeleteTask').style.display = 'none';
        this.updateProjectTagSuggestions();
        if (window.gcalSync) window.gcalSync.updateTaskModalUI(null);
        // Reset project/parent/deps fields for new task
        this._populateTaskModalProjectFields(null);
        document.getElementById('taskModal').classList.add('active');
        document.getElementById('taskTitle').focus();
      }

      openEditModal'''

content = replace_once(content, OLD_CREATE_ACTIVE, NEW_CREATE_ACTIVE, 'openCreateModal reset project fields')

# ═══════════════════════════════════════════════════════════════════════════
# PATCH 14: switchView - update sidebar active state + handle new views
# ═══════════════════════════════════════════════════════════════════════════
OLD_SWITCH_VIEW = '''      switchView(viewName) {
        if (this.currentView === 'notes' && viewName !== 'notes') {
          this.flushNoteSave();
        }
        this.currentView = viewName;

        // Update tabs
        document.querySelectorAll('.tab-btn').forEach(btn => {
          btn.classList.toggle('active', btn.dataset.view === viewName);
        });

        // Update views
        document.querySelectorAll('.view-panel').forEach(panel => {
          panel.classList.toggle('active', panel.id === `view-${viewName}`);
        });

        const filterBar = document.getElementById('taskFilterBar');
        if (filterBar) filterBar.style.display = viewName === 'notes' ? 'none' : '';

        const label = document.getElementById('headerPrimaryLabel');
        if (label) label.textContent = viewName === 'notes' ? 'New Note' : (viewName === 'goals' ? 'New Goal' : 'New Task');

        const search = document.getElementById('searchInput');
        if (search) {
          search.placeholder = viewName === 'notes' ? 'Search notes…' : 'Search tasks, notes, labels...';
        }

        this.renderAll();
      }'''

NEW_SWITCH_VIEW = '''      switchView(viewName) {
        if (this.currentView === 'notes' && viewName !== 'notes') {
          this.flushNoteSave();
        }
        this.currentView = viewName;
        localStorage.setItem('dm2_active_view', viewName);

        // Update sidebar nav items
        document.querySelectorAll('.sidebar-nav-item').forEach(btn => {
          btn.classList.toggle('active', btn.dataset.view === viewName);
        });
        // Update old tab-btns (kept for compatibility)
        document.querySelectorAll('.tab-btn').forEach(btn => {
          btn.classList.toggle('active', btn.dataset.view === viewName);
        });
        // Update mobile bottom nav
        document.querySelectorAll('.mobile-bottom-nav button').forEach(btn => {
          btn.classList.toggle('active', btn.dataset.view === viewName);
        });

        // Update views
        document.querySelectorAll('.view-panel').forEach(panel => {
          panel.classList.toggle('active', panel.id === `view-${viewName}`);
        });

        const filterBar = document.getElementById('taskFilterBar');
        if (filterBar) filterBar.style.display = (viewName === 'notes' || viewName === 'p2projects') ? 'none' : '';

        const label = document.getElementById('headerPrimaryLabel');
        if (label) {
          if (viewName === 'notes') label.textContent = 'New Note';
          else if (viewName === 'goals') label.textContent = 'New Goal';
          else if (viewName === 'p2projects') label.textContent = 'New Project';
          else label.textContent = 'New Task';
        }

        const search = document.getElementById('searchInput');
        if (search) {
          search.placeholder = viewName === 'notes' ? 'Search notes…' : 'Search tasks, notes, labels...';
        }

        // Close mobile sidebar on nav
        this.closeMobileSidebar();

        this.renderAll();
      }

      openMobileSidebar() {
        document.getElementById('app-sidebar').classList.add('mobile-open');
        document.getElementById('sidebarBackdrop').classList.add('visible');
      }

      closeMobileSidebar() {
        document.getElementById('app-sidebar').classList.remove('mobile-open');
        document.getElementById('sidebarBackdrop').classList.remove('visible');
      }'''

content = replace_once(content, OLD_SWITCH_VIEW, NEW_SWITCH_VIEW, 'switchView update sidebar')

# ═══════════════════════════════════════════════════════════════════════════
# PATCH 15: handleHeaderPrimary - handle p2projects
# ═══════════════════════════════════════════════════════════════════════════
OLD_HANDLE_PRIMARY = '''      handleHeaderPrimary() {
        if (this.currentView === 'notes') this.createNote();
        else if (this.currentView === 'goals') this.openGoalModal();
        else this.openCreateModal();
      }'''

NEW_HANDLE_PRIMARY = '''      handleHeaderPrimary() {
        if (this.currentView === 'notes') this.createNote();
        else if (this.currentView === 'goals') this.openGoalModal();
        else if (this.currentView === 'p2projects') this.openP2ProjectModal();
        else this.openCreateModal();
      }'''

content = replace_once(content, OLD_HANDLE_PRIMARY, NEW_HANDLE_PRIMARY, 'handleHeaderPrimary p2projects')

# ═══════════════════════════════════════════════════════════════════════════
# PATCH 16: renderAll - add renderP2Projects
# ═══════════════════════════════════════════════════════════════════════════
OLD_RENDER_ALL = '''      renderAll() {
        this.updateFilterDropdowns();
        this.updateProjectTagSuggestions();
        this.renderKanban();
        this.renderMatrix();
        this.renderProjects();
        this.renderList();
        this.renderGoals();
        this.renderNotes();
        this.updateHeaderBadges();
      }'''

NEW_RENDER_ALL = '''      renderAll() {
        this.updateFilterDropdowns();
        this.updateProjectTagSuggestions();
        this.renderKanban();
        this.renderMatrix();
        this.renderProjects();
        this.renderList();
        this.renderGoals();
        this.renderNotes();
        this.renderP2Projects();
        this.updateHeaderBadges();
      }'''

content = replace_once(content, OLD_RENDER_ALL, NEW_RENDER_ALL, 'renderAll add renderP2Projects')

# ═══════════════════════════════════════════════════════════════════════════
# PATCH 17: Add renderP2Projects + all P2 project methods AFTER renderProjects
# ═══════════════════════════════════════════════════════════════════════════

# Find the end of renderProjects method - look for a unique marker after it
OLD_AFTER_RENDER_PROJ = '''      getFilteredTasks() {
        const active = this.getActiveTasks();
        return active.filter(t => {'''

P2_PROJECTS_METHODS = '''
      // ═══════════════════════════════════════════════════════════════
      // P2 PROJECTS FEATURE
      // ═══════════════════════════════════════════════════════════════

      _computeP2Status(tasks) {
        if (!tasks || tasks.length === 0) return 'Not started';
        const allDone = tasks.every(t => t.Status === 'Done' || t.IsArchived);
        if (allDone) return 'Done';
        const anyActive = tasks.some(t => t.Status === 'Inprogress' || t.Status === 'Late' || t.Status === 'ReadytoDeploy');
        if (anyActive) return 'In progress';
        const anyStarted = tasks.some(t => t.Status !== 'To do' && !t.IsArchived);
        if (anyStarted) return 'In progress';
        return 'Not started';
      }

      renderP2Projects() {
        if (!this._p2Projects) return; // not loaded yet

        const grid = document.getElementById('p2ProjectGrid');
        const archGrid = document.getElementById('p2ArchivedGrid');
        const archSection = document.getElementById('p2ArchivedSection');
        if (!grid) return;

        const allTasks = this.tasks || [];
        const active = this._p2Projects.filter(p => !p.IsArchived);
        const archived = this._p2Projects.filter(p => p.IsArchived);

        // Update sidebar badge
        const badge = document.getElementById('badge-p2projects-count');
        if (badge) badge.textContent = active.length || '';

        grid.innerHTML = '';
        active.forEach((proj, idx) => {
          const projTasks = allTasks.filter(t => t.ProjectId === proj.ID && !t.IsArchived);
          const done = projTasks.filter(t => t.Status === 'Done').length;
          const total = projTasks.length;
          const pct = total > 0 ? Math.round((done / total) * 100) : 0;
          const status = this._computeP2Status(projTasks);
          const statusClass = status === 'Done' ? 'done' : (status === 'In progress' ? 'in-progress' : 'not-started');
          const statusLabel = status === 'Done' ? '✓ Done' : (status === 'In progress' ? '⚡ In progress' : '○ Not started');

          const card = document.createElement('div');
          card.className = `p2-project-card status-${statusClass}`;
          card.style.animationDelay = `${idx * 60}ms`;
          card.dataset.projId = proj.ID;
          card.innerHTML = `
            <div class="p2-card-top">
              <div class="p2-card-name">
                <span style="display:inline-block;width:9px;height:9px;border-radius:50%;background:${proj.Color};margin-right:6px;vertical-align:middle;"></span>
                ${escapeHtml(proj.Name)}
              </div>
              <span class="p2-status-badge ${statusClass}">${statusLabel}</span>
            </div>
            ${proj.Description ? `<div class="p2-card-desc">${escapeHtml(proj.Description)}</div>` : ''}
            <div class="p2-progress-bg">
              <div class="p2-progress-fill" style="width:${pct}%;background:${proj.Color};"></div>
            </div>
            <div class="p2-card-meta">
              <span>${total} task${total !== 1 ? 's' : ''}</span>
              <span>·</span>
              <span>${done} done (${pct}%)</span>
            </div>
            <div class="p2-card-actions">
              <button class="primary-action" onclick="event.stopPropagation();app.openP2Detail('${proj.ID}')">Open</button>
              <button onclick="event.stopPropagation();app.openP2EditProject('${proj.ID}')">Edit</button>
            </div>
          `;
          grid.appendChild(card);

          // Auto-archive if newly Done (guard against duplicate timers)
          if (status === 'Done' && total > 0) {
            card.classList.add('completing');
            if (!this._p2AutoArchiving) this._p2AutoArchiving = new Set();
            if (!this._p2AutoArchiving.has(proj.ID)) {
              this._p2AutoArchiving.add(proj.ID);
              setTimeout(() => {
                this.showToast(`🎉 Project "${proj.Name}" is complete! Auto-archiving…`);
                setTimeout(() => {
                  google.script.run
                    .withSuccessHandler(() => {
                      proj.IsArchived = true;
                      this._p2AutoArchiving.delete(proj.ID);
                      this.renderP2Projects();
                    })
                    .withFailureHandler(() => {
                      this._p2AutoArchiving.delete(proj.ID);
                    })
                    .archiveProject(proj.ID);
                }, 2000);
              }, 1500);
            }
          }
        });

        if (this._currentP2ProjectId) {
          this.renderP2TaskTree(this._currentP2ProjectId);
        }

        if (archived.length > 0) {
          archSection.style.display = '';
          document.getElementById('p2ArchivedLabel').textContent = `Archived (${archived.length})`;
          archGrid.innerHTML = '';
          archived.forEach(proj => {
            const projTasks = allTasks.filter(t => t.ProjectId === proj.ID);
            const done = projTasks.filter(t => t.Status === 'Done').length;
            const total = projTasks.length;
            const card = document.createElement('div');
            card.className = 'p2-project-card status-archived';
            card.innerHTML = `
              <div class="p2-card-top">
                <div class="p2-card-name">
                  <span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:${proj.Color};margin-right:6px;vertical-align:middle;"></span>
                  ${escapeHtml(proj.Name)}
                </div>
                <span style="font-size:10px;color:var(--text-tertiary);">Archived</span>
              </div>
              <div class="p2-card-meta" style="margin-top:6px;">${done}/${total} done</div>
              <div class="p2-card-actions">
                <button onclick="app.restoreP2Project('${proj.ID}')">Restore</button>
                <button onclick="app.openP2Detail('${proj.ID}')">View</button>
              </div>
            `;
            archGrid.appendChild(card);
          });
        } else {
          archSection.style.display = 'none';
        }
      }

      toggleP2Archived() {
        const grid = document.getElementById('p2ArchivedGrid');
        const chevron = document.getElementById('p2ArchivedChevron');
        if (!grid) return;
        grid.classList.toggle('open');
        chevron.style.transform = grid.classList.contains('open') ? 'rotate(180deg)' : '';
      }

      openP2Detail(projectId) {
        const proj = (this._p2Projects || []).find(p => p.ID === projectId);
        if (!proj) return;
        this._currentP2ProjectId = projectId;

        const panel = document.getElementById('view-p2projects');
        panel.classList.add('detail-open');

        document.getElementById('p2DetailTitle').textContent = proj.Name;
        document.getElementById('p2DetailDesc').textContent = proj.Description || '';

        this.renderP2TaskTree(projectId);
      }

      closeP2Detail() {
        const panel = document.getElementById('view-p2projects');
        panel.classList.remove('detail-open');
        this._currentP2ProjectId = null;
      }

      renderP2TaskTree(projectId) {
        const tree = document.getElementById('p2TaskTree');
        if (!tree) return;
        const allTasks = (this.tasks || []).filter(t => t.ProjectId === projectId && !t.IsArchived);
        // top-level tasks
        const topLevel = allTasks.filter(t => !t.ParentTaskId);
        // helper: get subtasks
        const getSubtasks = (parentId, depth = 0) => {
          const subs = allTasks.filter(t => t.ParentTaskId === parentId);
          return subs.flatMap(st => [
            { task: st, depth: depth + 1 },
            ...getSubtasks(st.ID, depth + 1)
          ]);
        };

        const rows = topLevel.flatMap(t => [{ task: t, depth: 0 }, ...getSubtasks(t.ID)]);

        tree.innerHTML = rows.map(({ task: t, depth }) => {
          const isDone = t.Status === 'Done';
          const blockedByIds = (t.DependsOn || []).filter(depId => {
            const dep = (this.tasks || []).find(x => x.ID === depId);
            return dep && dep.Status !== 'Done';
          });
          const isBlocked = blockedByIds.length > 0;
          const countdown = this.getDueCountdown(t.DueDate, t.Status);

          let depBadge = '';
          if (isBlocked) {
            const depNames = blockedByIds.map(id => {
              const dep = (this.tasks || []).find(x => x.ID === id);
              return dep ? dep.Title : id;
            });
            depBadge = `<span class="p2-dep-badge">🔒 Waiting: ${escapeHtml(depNames.join(', '))}</span>`;
          }

          const statusColors = { 'To do': 'var(--status-todo)', 'Inprogress': 'var(--status-inprogress)', 'Done': 'var(--status-done)', 'Late': 'var(--status-late)', 'ReadytoDeploy': 'var(--status-readytodeploy)' };
          const statusDot = `<span style="display:inline-block;width:7px;height:7px;border-radius:50%;background:${statusColors[t.Status]||'#aaa'};flex-shrink:0;"></span>`;

          return `<div class="p2-task-row${isDone ? ' done-task' : ''}${isBlocked ? ' is-blocked' : ''}${depth > 0 ? ' is-subtask' : ''}"
            style="margin-left:${depth * 24}px;"
            onclick="app.openEditModal('${t.ID}')">
            ${statusDot}
            <span class="p2-task-row-title">${escapeHtml(t.Title)}</span>
            ${depBadge}
            <span class="due-badge ${countdown.className}" style="font-size:10px;">${countdown.text}</span>
            <button type="button" class="btn-sm" style="font-size:10px;padding:2px 7px;flex-shrink:0;"
              onclick="event.stopPropagation();app.openCreateSubtask('${t.ID}', '${projectId}')">+Sub</button>
          </div>`;
        }).join('');

        if (rows.length === 0) {
          tree.innerHTML = '<div style="color:var(--text-tertiary);font-size:13px;padding:20px 0;">No tasks in this project yet. Click "+ Add Task" to create one.</div>';
        }
      }

      openP2AddTask(parentId) {
        // Open create modal pre-filled with current project
        this.openCreateModal();
        // Set project dropdown after modal opens
        setTimeout(() => {
          const sel = document.getElementById('taskProjectId');
          if (sel && this._currentP2ProjectId) {
            sel.value = this._currentP2ProjectId;
            this.handleTaskProjectChange();
          }
          if (parentId) {
            const parentSel = document.getElementById('taskParentId');
            if (parentSel) parentSel.value = parentId;
          }
        }, 50);
      }

      openCreateSubtask(parentTaskId, projectId) {
        this.openCreateModal();
        setTimeout(() => {
          const psel = document.getElementById('taskProjectId');
          if (psel && projectId) {
            psel.value = projectId;
            this.handleTaskProjectChange();
          }
          const ppsel = document.getElementById('taskParentId');
          if (ppsel) ppsel.value = parentTaskId;
        }, 50);
      }

      openP2ProjectModal(projectId) {
        const modal = document.getElementById('p2ProjectModal');
        const archBtn = document.getElementById('p2BtnArchive');
        if (projectId) {
          const proj = (this._p2Projects || []).find(p => p.ID === projectId);
          if (!proj) return;
          document.getElementById('p2ModalTitle').textContent = 'Edit Project';
          document.getElementById('p2ProjectId').value = proj.ID;
          document.getElementById('p2ProjectName').value = proj.Name;
          document.getElementById('p2ProjectDesc').value = proj.Description || '';
          document.getElementById('p2ProjectColor').value = proj.Color || '#0071e3';
          if (archBtn) archBtn.style.display = 'inline-flex';
        } else {
          document.getElementById('p2ModalTitle').textContent = 'New Project';
          document.getElementById('p2ProjectId').value = '';
          document.getElementById('p2ProjectName').value = '';
          document.getElementById('p2ProjectDesc').value = '';
          document.getElementById('p2ProjectColor').value = '#0071e3';
          if (archBtn) archBtn.style.display = 'none';
        }
        modal.classList.add('active');
      }

      openP2EditProject(projectId) {
        this.openP2ProjectModal(projectId || this._currentP2ProjectId);
      }

      closeP2ProjectModal() {
        document.getElementById('p2ProjectModal').classList.remove('active');
      }

      handleP2ModalBackdropClick(e) {
        if (e.target === document.getElementById('p2ProjectModal')) this.closeP2ProjectModal();
      }

      handleSaveP2Project(e) {
        e.preventDefault();
        const id = document.getElementById('p2ProjectId').value;
        const data = {
          ID: id || undefined,
          Name: document.getElementById('p2ProjectName').value.trim(),
          Description: document.getElementById('p2ProjectDesc').value.trim(),
          Color: document.getElementById('p2ProjectColor').value,
          Status: 'Not started',
          IsArchived: false
        };

        google.script.run
          .withSuccessHandler(res => {
            if (!res.success) return;
            const saved = res.project;
            if (id) {
              const idx = (this._p2Projects || []).findIndex(p => p.ID === id);
              if (idx !== -1) this._p2Projects[idx] = { ...this._p2Projects[idx], ...data, ID: saved.ID };
            } else {
              if (!this._p2Projects) this._p2Projects = [];
              this._p2Projects.unshift({ ...data, ID: saved.ID, CreatedAt: new Date().toISOString() });
            }
            this.closeP2ProjectModal();
            this.renderP2Projects();
            this.showToast(id ? 'Project updated' : 'Project created');
          })
          .withFailureHandler(err => this.showToast('Error saving project: ' + err.message, 'error'))
          .saveProject(data);
      }

      archiveP2Project() {
        const id = document.getElementById('p2ProjectId').value;
        if (!id) return;
        if (!confirm('Archive this project?')) return;
        google.script.run
          .withSuccessHandler(() => {
            const proj = (this._p2Projects || []).find(p => p.ID === id);
            if (proj) proj.IsArchived = true;
            this.closeP2ProjectModal();
            this.renderP2Projects();
            this.showToast('Project archived');
          })
          .withFailureHandler(err => this.showToast('Error: ' + err.message, 'error'))
          .archiveProject(id);
      }

      restoreP2Project(id) {
        const proj = (this._p2Projects || []).find(p => p.ID === id);
        if (!proj) return;
        google.script.run
          .withSuccessHandler(() => {
            proj.IsArchived = false;
            this.renderP2Projects();
            this.showToast('Project restored');
          })
          .withFailureHandler(err => this.showToast('Error: ' + err.message, 'error'))
          .saveProject({ ...proj, IsArchived: false });
      }

      // Populate task modal project/parent/depends fields
      _populateTaskModalProjectFields(task) {
        window._currentDepsSelection = task ? (task.DependsOn || []) : [];

        // Project dropdown
        const psel = document.getElementById('taskProjectId');
        if (psel) {
          psel.innerHTML = '<option value="">— No Project —</option>';
          (this._p2Projects || []).filter(p => !p.IsArchived).forEach(proj => {
            const opt = document.createElement('option');
            opt.value = proj.ID;
            opt.textContent = proj.Name;
            if (task && task.ProjectId === proj.ID) opt.selected = true;
            psel.appendChild(opt);
          });
        }

        // Parent task dropdown (tasks without a parent, excluding current task)
        const ppsel = document.getElementById('taskParentId');
        if (ppsel) {
          ppsel.innerHTML = '<option value="">— None (top-level) —</option>';
          const projectId = task ? task.ProjectId : null;
          const eligibleParents = (this.tasks || []).filter(t =>
            !t.IsArchived && t.ID !== (task ? task.ID : null) &&
            (projectId ? t.ProjectId === projectId : true)
          );
          eligibleParents.forEach(t => {
            const opt = document.createElement('option');
            opt.value = t.ID;
            opt.textContent = t.Title;
            if (task && task.ParentTaskId === t.ID) opt.selected = true;
            ppsel.appendChild(opt);
          });
        }

        // Render deps chips
        this._renderDepsChips();
      }

      _renderDepsChips() {
        const wrap = document.getElementById('depsChipsWrap');
        if (!wrap) return;
        // Remove existing chips (not the input)
        wrap.querySelectorAll('.dep-chip').forEach(c => c.remove());
        (window._currentDepsSelection || []).forEach(depId => {
          const task = (this.tasks || []).find(t => t.ID === depId);
          const chip = document.createElement('div');
          chip.className = 'dep-chip';
          chip.dataset.id = depId;
          chip.innerHTML = `<span>${escapeHtml(task ? task.Title : depId)}</span><button type="button" onclick="app.removeDep('${depId}')">×</button>`;
          wrap.insertBefore(chip, wrap.querySelector('#depsSearchInput'));
        });
      }

      showDepsDropdown() {
        const dd = document.getElementById('depsDropdown');
        if (!dd) return;
        dd.style.display = 'block';
        this.filterDepsOptions('');
      }

      hideDepsDropdown() {
        setTimeout(() => {
          const dd = document.getElementById('depsDropdown');
          if (dd) dd.style.display = 'none';
        }, 200);
      }

      filterDepsOptions(query) {
        const dd = document.getElementById('depsDropdown');
        if (!dd) return;
        const psel = document.getElementById('taskProjectId');
        const projectId = psel ? psel.value : null;
        const currentId = document.getElementById('taskId').value;
        const q = query.toLowerCase();
        const eligible = (this.tasks || []).filter(t =>
          !t.IsArchived &&
          t.ID !== currentId &&
          !(window._currentDepsSelection || []).includes(t.ID) &&
          (projectId ? t.ProjectId === projectId : true) &&
          (!q || t.Title.toLowerCase().includes(q))
        ).slice(0, 20);

        dd.innerHTML = eligible.map(t =>
          `<div style="padding:8px 12px;cursor:pointer;font-size:12px;color:var(--text-primary);border-radius:6px;" onmousedown="app.addDep('${t.ID}')">${escapeHtml(t.Title)}</div>`
        ).join('') || '<div style="padding:8px 12px;font-size:12px;color:var(--text-tertiary);">No tasks found</div>';
      }

      addDep(taskId) {
        if (!window._currentDepsSelection) window._currentDepsSelection = [];
        if (!window._currentDepsSelection.includes(taskId)) {
          window._currentDepsSelection.push(taskId);
          this._renderDepsChips();
        }
        const inp = document.getElementById('depsSearchInput');
        if (inp) inp.value = '';
      }

      removeDep(taskId) {
        window._currentDepsSelection = (window._currentDepsSelection || []).filter(id => id !== taskId);
        this._renderDepsChips();
      }

      handleTaskProjectChange() {
        // When project changes, re-filter parent task options and deps
        const taskId = document.getElementById('taskId').value;
        const existing = taskId ? this.tasks.find(t => t.ID === taskId) : null;
        const psel = document.getElementById('taskProjectId');
        const projectId = psel ? psel.value : null;

        const ppsel = document.getElementById('taskParentId');
        if (ppsel) {
          const currentParent = ppsel.value;
          ppsel.innerHTML = '<option value="">— None (top-level) —</option>';
          (this.tasks || []).filter(t =>
            !t.IsArchived && t.ID !== taskId &&
            (projectId ? t.ProjectId === projectId : true)
          ).forEach(t => {
            const opt = document.createElement('option');
            opt.value = t.ID;
            opt.textContent = t.Title;
            if (t.ID === currentParent) opt.selected = true;
            ppsel.appendChild(opt);
          });
        }

        // Clear deps that are from other project
        if (projectId) {
          window._currentDepsSelection = (window._currentDepsSelection || []).filter(depId => {
            const dep = (this.tasks || []).find(t => t.ID === depId);
            return dep && dep.ProjectId === projectId;
          });
          this._renderDepsChips();
        }
      }

      getFilteredTasks() {
        const active = this.getActiveTasks();
        return active.filter(t => {'''

content = replace_once(content, OLD_AFTER_RENDER_PROJ, P2_PROJECTS_METHODS, 'add P2 project methods')

# ═══════════════════════════════════════════════════════════════════════════
# PATCH 18: Load projects on app init (after tasks are loaded)
# ═══════════════════════════════════════════════════════════════════════════
OLD_TASKS_LOADED = '''          google.script.run
            .withSuccessHandler(response => {
              this.tasks = (response.tasks || []);'''

NEW_TASKS_LOADED = '''          google.script.run
            .withSuccessHandler(response => {
              this.tasks = (response.tasks || []);'''
# This one's safe to skip - we'll load projects separately via init

# Find app init / loadTasks to piggyback project loading
OLD_LOAD_TASKS_FN = '''      loadTasks() {'''

# Find the full loadTasks function body by looking at what comes after
# Instead, let's find a distinctive part of the success handler
# Find where tasks are assigned and add project load

# Search for where tasks get set + renderAll called
OLD_TASK_RENDER_ALL = '''                this.tasks = this.normalizeLoadedTasks(res.tasks);
                this.userEmail = res.userEmail || 'My Account';'''

NEW_TASK_RENDER_ALL = '''                this.tasks = this.normalizeLoadedTasks(res.tasks);
                // Load projects alongside tasks
                if (!this._p2Projects) {
                  google.script.run
                    .withSuccessHandler(pres => {
                      this._p2Projects = pres.projects || [];
                      this.renderP2Projects();
                      this.renderKanban();
                      this.renderMatrix();
                    })
                    .withFailureHandler(() => { this._p2Projects = []; })
                    .getProjects();
                }
                this.userEmail = res.userEmail || 'My Account';'''

content = replace_once(content, OLD_TASK_RENDER_ALL, NEW_TASK_RENDER_ALL, 'load projects on task load')

# ═══════════════════════════════════════════════════════════════════════════
# PATCH 19: Restore active view from localStorage on app start
# ═══════════════════════════════════════════════════════════════════════════
OLD_INIT_SWITCH = '''        const savedView = localStorage.getItem('dm2_last_view') || 'kanban';
        this.switchView(savedView);'''

NEW_INIT_SWITCH = '''        const savedView = localStorage.getItem('dm2_active_view') || localStorage.getItem('dm2_last_view') || 'kanban';
        this.switchView(savedView);'''

if OLD_INIT_SWITCH in content:
    content = replace_once(content, OLD_INIT_SWITCH, NEW_INIT_SWITCH, 'restore view from localStorage')

# ═══════════════════════════════════════════════════════════════════════════
# PATCH 20: Add project color dot to kanban task cards
# ═══════════════════════════════════════════════════════════════════════════
# Find where task card title is rendered in kanban
OLD_KANBAN_CARD_TITLE = '''          <div class="task-card-title">${escapeHtml(task.Title)}</div>'''

NEW_KANBAN_CARD_TITLE = '''          <div class="task-card-title">${escapeHtml(task.Title)}</div>
          ${(() => {
            if (!task.ProjectId) return '';
            const proj = (this._p2Projects || []).find(p => p.ID === task.ProjectId);
            if (!proj) return '';
            return `<div class="task-project-dot" onclick="event.stopPropagation();app.switchView('p2projects');app.openP2Detail('${proj.ID}')" title="Open project"><span class="dot" style="background:${proj.Color};"></span><span>${escapeHtml(proj.Name)}</span></div>`;
          })()}'''

if OLD_KANBAN_CARD_TITLE in content:
    content = replace_once(content, OLD_KANBAN_CARD_TITLE, NEW_KANBAN_CARD_TITLE, 'kanban card project dot')

# ═══════════════════════════════════════════════════════════════════════════
# WRITE OUTPUT
# ═══════════════════════════════════════════════════════════════════════════
open(src, 'w', encoding='utf-8', newline='\n').write(content)
print(f"Patched successfully. Lines: {len(content.splitlines())}")
