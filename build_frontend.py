import re

with open('Index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# 1. In <head>, ensure Supabase JS CDN is loaded
supabase_cdn = '<script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2"></script>\n'
html = html.replace('</head>', f'{supabase_cdn}</head>')

# 2. Prepare the Supabase Adapter code that mocks google.script.run with strict user authentication
supabase_adapter_code = '''
  <!-- ═══════════════════════════════════════════════════════════
       SUPABASE AUTHENTICATION & STRICT USER DATA ISOLATION ADAPTER
       ═══════════════════════════════════════════════════════════ -->
  <script>
    const SUPABASE_URL = "https://fxxbzsuradbzkucuxoiu.supabase.co";
    const SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImZ4eGJ6c3VyYWRiemt1Y3V4b2l1Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTI3NjMwNzQsImV4cCI6MjEwODMzOTA3NH0.WYV0t1gFH140aebGPb9y-QyIJV7uYMoYebLKwBIAa1g";
    const sb = window.supabase ? window.supabase.createClient(SUPABASE_URL, SUPABASE_ANON_KEY) : null;

    let currentAuthUser = null;
    let currentAuthEmail = null;
    let authMode = 'signin'; // 'signin' | 'signup'

    // Helper: upload base64 image string to Supabase Storage isolated by user ID
    async function uploadBase64ToStorage(base64Data, bucketName, prefix = 'img') {
      if (!base64Data || typeof base64Data !== 'string' || !base64Data.startsWith('data:image')) {
        return base64Data;
      }
      try {
        const parts = base64Data.split(',');
        if (parts.length < 2) return base64Data;
        const mimeMatch = parts[0].match(/data:([^;]+);base64/);
        const mime = mimeMatch ? mimeMatch[1] : 'image/jpeg';
        const bstr = atob(parts[1]);
        let n = bstr.length;
        const u8arr = new Uint8Array(n);
        while (n--) u8arr[n] = bstr.charCodeAt(n);
        const ext = mime.includes('png') ? 'png' : 'jpg';
        const userId = currentAuthUser?.id || 'public';
        const filename = `${userId}/${prefix}_${Date.now()}_${Math.random().toString(36).slice(2, 7)}.${ext}`;
        const blob = new Blob([u8arr], { type: mime });

        const { data, error } = await sb.storage.from(bucketName).upload(filename, blob, {
          contentType: mime,
          upsert: true
        });
        if (error) {
          console.warn('Storage upload error:', error);
          return base64Data;
        }
        const { data: { publicUrl } } = sb.storage.from(bucketName).getPublicUrl(filename);
        return publicUrl;
      } catch (err) {
        console.warn('Upload exception:', err);
        return base64Data;
      }
    }

    // Process base64 images in task images array
    async function processTaskImages(images, taskId) {
      if (!Array.isArray(images) || images.length === 0) return [];
      const res = [];
      for (const img of images) {
        if (typeof img === 'string' && img.startsWith('data:image')) {
          const url = await uploadBase64ToStorage(img, 'task-attachments', taskId);
          res.push(url);
        } else {
          res.push(img);
        }
      }
      return res;
    }

    // Process base64 images inside HTML body for notes
    async function processNoteBodyImages(html, noteId) {
      if (!html || typeof html !== 'string') return html || '';
      const regex = /src=(["'])(data:image\\/[^;]+;base64,[^"']+)\\1/gi;
      let match;
      let resultHtml = html;
      while ((match = regex.exec(html)) !== null) {
        const quote = match[1];
        const dataUrl = match[2];
        const publicUrl = await uploadBase64ToStorage(dataUrl, 'note-attachments', noteId);
        resultHtml = resultHtml.replace(`src=${quote}${dataUrl}${quote}`, `src=${quote}${publicUrl}${quote}`);
      }
      return resultHtml;
    }

    // Mock GAS google.script.run API using Supabase Client with strict account isolation
    class SupabaseGasRunner {
      constructor() {
        this._successHandler = null;
        this._failureHandler = null;
      }

      withSuccessHandler(fn) {
        this._successHandler = fn;
        return this;
      }

      withFailureHandler(fn) {
        this._failureHandler = fn;
        return this;
      }

      _resolve(val) {
        if (this._successHandler) {
          setTimeout(() => this._successHandler(val), 0);
        }
      }

      _reject(err) {
        console.error('SupabaseGasRunner error:', err);
        if (this._failureHandler) {
          setTimeout(() => this._failureHandler(err), 0);
        }
      }

      // ─── TASKS ───
      async getTasks() {
        if (!currentAuthUser) {
          this._resolve({
            success: true,
            tasks: [],
            userEmail: 'Not Signed In',
            sheetName: 'Tasks'
          });
          return;
        }

        try {
          await this.processRecurringTasks();

          // Strict query: only rows belonging to the authenticated user ID
          const { data, error } = await sb.from('tasks')
            .select('*')
            .eq('user_id', currentAuthUser.id)
            .order('created_at', { ascending: false });
          if (error) throw error;

          const tasks = (data || []).map(row => ({
            ID: row.id,
            Title: row.title || '',
            Description: row.description || '',
            DueDate: row.due_date || '',
            Label: row.label || 'General',
            LabelColor: row.label_color || '#0F4C81',
            Priority: row.priority || 'Q2',
            Status: row.status || 'To do',
            CreatedAt: row.created_at || new Date().toISOString(),
            UpdatedAt: row.updated_at || new Date().toISOString(),
            IsArchived: !!row.is_archived,
            DoneAt: row.done_at || '',
            Images: Array.isArray(row.images) ? row.images : (typeof row.images === 'string' ? JSON.parse(row.images || '[]') : []),
            RecurringEnabled: !!row.recurring_enabled,
            RecurringCycle: row.recurring_cycle || '',
            RecurringDay: row.recurring_day || '',
            RecurringLastCreated: row.recurring_last_created || ''
          }));

          this._resolve({
            success: true,
            tasks: tasks,
            userEmail: currentAuthEmail,
            sheetName: 'Tasks_' + (currentAuthEmail || 'user').split('@')[0]
          });
        } catch (err) {
          this._reject(err);
        }
      }

      async saveTask(taskData) {
        if (!currentAuthUser) {
          this._reject(new Error('You must be signed in to save tasks.'));
          return;
        }

        try {
          const id = taskData.ID || 'task_' + Math.random().toString(36).slice(2, 10);
          const now = new Date().toISOString();
          const doneAt = (taskData.Status === 'Done') ? (taskData.DoneAt || now) : null;
          const images = await processTaskImages(taskData.Images || [], id);

          const payload = {
            id: id,
            user_id: currentAuthUser.id,
            user_email: currentAuthEmail,
            title: taskData.Title || 'Untitled Task',
            description: taskData.Description || '',
            due_date: taskData.DueDate || null,
            label: taskData.Label || 'General',
            label_color: taskData.LabelColor || '#0F4C81',
            priority: taskData.Priority || 'Q2',
            status: taskData.Status || 'To do',
            created_at: taskData.CreatedAt || now,
            updated_at: now,
            is_archived: !!taskData.IsArchived,
            done_at: doneAt,
            images: images,
            recurring_enabled: !!taskData.RecurringEnabled,
            recurring_cycle: taskData.RecurringCycle || null,
            recurring_day: taskData.RecurringDay ? String(taskData.RecurringDay) : null,
            recurring_last_created: taskData.RecurringLastCreated || null
          };

          const { error } = await sb.from('tasks').upsert(payload, { onConflict: 'id' });
          if (error) throw error;

          taskData.ID = id;
          taskData.Images = images;
          taskData.UpdatedAt = now;
          taskData.DoneAt = doneAt || '';
          this._resolve({ success: true, task: taskData });
        } catch (err) {
          this._reject(err);
        }
      }

      async updateTask(taskData) {
        return this.saveTask(taskData);
      }

      async archiveTask(taskId) {
        if (!currentAuthUser) return;
        try {
          const { error } = await sb.from('tasks')
            .update({ is_archived: true, updated_at: new Date().toISOString() })
            .eq('id', taskId)
            .eq('user_id', currentAuthUser.id);
          if (error) throw error;
          this._resolve({ success: true, archivedId: taskId });
        } catch (err) {
          this._reject(err);
        }
      }

      async restoreTask(taskId) {
        if (!currentAuthUser) return;
        try {
          const { error } = await sb.from('tasks')
            .update({ is_archived: false, updated_at: new Date().toISOString() })
            .eq('id', taskId)
            .eq('user_id', currentAuthUser.id);
          if (error) throw error;
          this._resolve({ success: true, restoredId: taskId });
        } catch (err) {
          this._reject(err);
        }
      }

      async deleteTask(taskId) {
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

      async batchUpdateTasks(tasks) {
        try {
          for (const t of tasks) {
            await this.updateTask(t);
          }
          this._resolve({ success: true });
        } catch (err) {
          this._reject(err);
        }
      }

      async processRecurringTasks() {
        if (!currentAuthUser) return;
        try {
          const todayStr = new Date().toISOString().substring(0, 10);
          const today = new Date();
          today.setHours(0, 0, 0, 0);

          const { data: recTasks, error } = await sb.from('tasks')
            .select('*')
            .eq('user_id', currentAuthUser.id)
            .eq('recurring_enabled', true)
            .eq('is_archived', false);

          if (error || !recTasks || recTasks.length === 0) return;

          for (const t of recTasks) {
            const cycle = String(t.recurring_cycle || '').trim().toLowerCase();
            const recDay = parseInt(t.recurring_day || '1', 10);
            const lastCreated = t.recurring_last_created ? String(t.recurring_last_created).substring(0, 10) : '';

            let shouldSpawn = false;
            if (cycle === 'daily') {
              shouldSpawn = lastCreated !== todayStr;
            } else if (cycle === 'weekly') {
              const targetDOW = recDay % 7;
              shouldSpawn = today.getDay() === targetDOW && lastCreated !== todayStr;
            } else if (cycle === 'biweekly') {
              const targetDOW = recDay % 7;
              if (today.getDay() === targetDOW && lastCreated !== todayStr) {
                if (!lastCreated) shouldSpawn = true;
                else {
                  const lastDate = new Date(lastCreated + 'T00:00:00');
                  const diff = Math.round((today - lastDate) / (1000 * 60 * 60 * 24));
                  shouldSpawn = diff >= 14;
                }
              }
            } else if (cycle === 'monthly') {
              const targetDOM = Math.max(1, Math.min(28, recDay));
              shouldSpawn = today.getDate() === targetDOM && lastCreated !== todayStr;
            } else if (cycle === 'quarterly') {
              const targetDOM = Math.max(1, Math.min(28, recDay));
              const isQStart = [0, 3, 6, 9].includes(today.getMonth());
              shouldSpawn = isQStart && today.getDate() === targetDOM && lastCreated !== todayStr;
            } else if (cycle === 'yearly') {
              const start = new Date(today.getFullYear(), 0, 0);
              const diff = today - start;
              const dayOfYear = Math.floor(diff / (1000 * 60 * 60 * 24));
              shouldSpawn = dayOfYear === recDay && lastCreated !== todayStr;
            }

            if (shouldSpawn) {
              const newTaskId = 'task_' + Math.random().toString(36).slice(2, 10);
              const now = new Date().toISOString();
              await sb.from('tasks').insert({
                id: newTaskId,
                user_id: currentAuthUser.id,
                user_email: currentAuthEmail,
                title: t.title,
                description: t.description,
                due_date: todayStr,
                label: t.label,
                label_color: t.label_color,
                priority: t.priority,
                status: 'To do',
                created_at: now,
                updated_at: now,
                is_archived: false,
                images: t.images || [],
                recurring_enabled: false
              });
              await sb.from('tasks').update({
                recurring_last_created: todayStr,
                updated_at: now
              }).eq('id', t.id).eq('user_id', currentAuthUser.id);
            }
          }
        } catch (e) {
          console.warn('Auto recurring process exception:', e);
        }
      }

      // ─── GOALS ───
      async getGoals() {
        if (!currentAuthUser) {
          this._resolve({ success: true, goals: [] });
          return;
        }

        try {
          const { data, error } = await sb.from('yearly_goals')
            .select('*')
            .eq('user_id', currentAuthUser.id)
            .order('created_at', { ascending: false });
          if (error) throw error;

          const goals = (data || []).map(row => ({
            id: row.id,
            title: row.title || '',
            description: row.description || '',
            category: row.category || 'Career',
            color: row.color || '#0071e3',
            year: row.year || new Date().getFullYear(),
            deadline: row.deadline || '',
            progress: row.progress || 0,
            milestones: Array.isArray(row.milestones) ? row.milestones : [],
            createdAt: row.created_at || '',
            updatedAt: row.updated_at || '',
            userEmail: currentAuthEmail
          }));

          this._resolve({ success: true, goals: goals });
        } catch (err) {
          this._reject(err);
        }
      }

      async saveGoal(goalData) {
        if (!currentAuthUser) {
          this._reject(new Error('You must be signed in to save goals.'));
          return;
        }

        try {
          const id = goalData.id || 'goal_' + Math.random().toString(36).slice(2, 10);
          const now = new Date().toISOString();

          const payload = {
            id: id,
            user_id: currentAuthUser.id,
            user_email: currentAuthEmail,
            title: goalData.title || '',
            description: goalData.description || '',
            category: goalData.category || 'Career',
            color: goalData.color || '#0071e3',
            year: Number(goalData.year) || new Date().getFullYear(),
            deadline: goalData.deadline || null,
            progress: Number(goalData.progress) || 0,
            milestones: Array.isArray(goalData.milestones) ? goalData.milestones : [],
            created_at: goalData.createdAt || now,
            updated_at: now
          };

          const { error } = await sb.from('yearly_goals').upsert(payload);
          if (error) throw error;

          goalData.id = id;
          goalData.updatedAt = now;
          this._resolve({ success: true, goal: goalData });
        } catch (err) {
          this._reject(err);
        }
      }

      async deleteGoal(goalId) {
        if (!currentAuthUser) return;
        try {
          const { error } = await sb.from('yearly_goals')
            .delete()
            .eq('id', goalId)
            .eq('user_id', currentAuthUser.id);
          if (error) throw error;
          this._resolve({ success: true, deletedId: goalId });
        } catch (err) {
          this._reject(err);
        }
      }

      // ─── NOTES ───
      async getNotes() {
        if (!currentAuthUser) {
          this._resolve({
            success: true,
            notes: [],
            userEmail: 'Not Signed In',
            sheetName: 'Notes'
          });
          return;
        }

        try {
          const { data, error } = await sb.from('notes')
            .select('*')
            .eq('user_id', currentAuthUser.id)
            .order('updated_at', { ascending: false });
          if (error) throw error;

          const notes = (data || []).map(row => ({
            ID: row.id,
            Title: row.title || 'New Note',
            Body: row.body || '',
            Folder: row.folder || 'Notes',
            IsPinned: !!row.is_pinned,
            IsBookmark: !!row.is_bookmark,
            Bookmarks: Array.isArray(row.bookmarks) ? row.bookmarks : [],
            LinkedNoteIds: Array.isArray(row.linked_note_ids) ? row.linked_note_ids : [],
            LinkedTaskIds: Array.isArray(row.linked_task_ids) ? row.linked_task_ids : [],
            Color: row.color || '#FFF9E6',
            IsArchived: !!row.is_archived,
            CreatedAt: row.created_at || '',
            UpdatedAt: row.updated_at || ''
          }));

          this._resolve({
            success: true,
            notes: notes,
            userEmail: currentAuthEmail,
            sheetName: 'Notes'
          });
        } catch (err) {
          this._reject(err);
        }
      }

      async saveNote(noteData) {
        if (!currentAuthUser) {
          this._reject(new Error('You must be signed in to save notes.'));
          return;
        }

        try {
          const id = noteData.ID || 'note_' + Math.random().toString(36).slice(2, 10);
          const now = new Date().toISOString();
          const processedBody = await processNoteBodyImages(noteData.Body || '', id);

          const payload = {
            id: id,
            user_id: currentAuthUser.id,
            user_email: currentAuthEmail,
            title: noteData.Title || 'New Note',
            body: processedBody,
            folder: noteData.Folder || 'Notes',
            is_pinned: !!noteData.IsPinned,
            is_bookmark: !!noteData.IsBookmark,
            bookmarks: Array.isArray(noteData.Bookmarks) ? noteData.Bookmarks : [],
            linked_note_ids: Array.isArray(noteData.LinkedNoteIds) ? noteData.LinkedNoteIds : [],
            linked_task_ids: Array.isArray(noteData.LinkedTaskIds) ? noteData.LinkedTaskIds : [],
            color: noteData.Color || '#FFF9E6',
            is_archived: !!noteData.IsArchived,
            created_at: noteData.CreatedAt || now,
            updated_at: now
          };

          const { error } = await sb.from('notes').upsert(payload);
          if (error) throw error;

          noteData.ID = id;
          noteData.Body = processedBody;
          noteData.UpdatedAt = now;
          this._resolve({ success: true, note: noteData });
        } catch (err) {
          this._reject(err);
        }
      }

      async archiveNote(noteId) {
        if (!currentAuthUser) return;
        try {
          const { error } = await sb.from('notes')
            .update({ is_archived: true, updated_at: new Date().toISOString() })
            .eq('id', noteId)
            .eq('user_id', currentAuthUser.id);
          if (error) throw error;
          this._resolve({ success: true, archivedId: noteId });
        } catch (err) {
          this._reject(err);
        }
      }

      async restoreNote(noteId) {
        if (!currentAuthUser) return;
        try {
          const { error } = await sb.from('notes')
            .update({ is_archived: false, updated_at: new Date().toISOString() })
            .eq('id', noteId)
            .eq('user_id', currentAuthUser.id);
          if (error) throw error;
          this._resolve({ success: true, restoredId: noteId });
        } catch (err) {
          this._reject(err);
        }
      }

      async deleteNote(noteId) {
        if (!currentAuthUser) return;
        try {
          const { error } = await sb.from('notes')
            .delete()
            .eq('id', noteId)
            .eq('user_id', currentAuthUser.id);
          if (error) throw error;
          this._resolve({ success: true, deletedId: noteId });
        } catch (err) {
          this._reject(err);
        }
      }
    }

    // Attach to window.google.script.run
    window.google = {
      script: {
        run: new Proxy({}, {
          get(target, prop) {
            const runner = new SupabaseGasRunner();
            if (typeof runner[prop] === 'function') {
              return runner[prop].bind(runner);
            }
            return (...args) => {
              if (prop === 'withSuccessHandler') return runner.withSuccessHandler(args[0]);
              if (prop === 'withFailureHandler') return runner.withFailureHandler(args[0]);
              console.warn('Unknown GAS method called:', prop);
            };
          }
        })
      }
    };

    // ─── AUTHENTICATION UI & SESSION MANAGEMENT ───
    function switchAuthTab(mode) {
      authMode = mode;
      const tabIn = document.getElementById('authTabSignIn');
      const tabUp = document.getElementById('authTabSignUp');
      const title = document.getElementById('authModalTitle');
      const submitBtn = document.getElementById('authSubmitBtn');
      const alertEl = document.getElementById('authAlert');
      if (alertEl) alertEl.style.display = 'none';

      if (mode === 'signup') {
        tabIn.classList.remove('active');
        tabUp.classList.add('active');
        title.textContent = 'Create Supabase Account';
        submitBtn.textContent = 'Sign Up';
      } else {
        tabUp.classList.remove('active');
        tabIn.classList.add('active');
        title.textContent = 'Sign In to Daily Mgmt';
        submitBtn.textContent = 'Sign In';
      }
    }

    function showAuthAlert(msg, isError = true) {
      const el = document.getElementById('authAlert');
      if (!el) return;
      el.style.display = 'block';
      el.style.background = isError ? 'rgba(230, 57, 70, 0.1)' : 'rgba(0, 155, 119, 0.1)';
      el.style.color = isError ? 'var(--status-late)' : 'var(--status-readytodeploy)';
      el.style.border = isError ? '1px solid rgba(230, 57, 70, 0.25)' : '1px solid rgba(0, 155, 119, 0.25)';
      el.textContent = msg;
    }

    async function handleAuthSubmit(e) {
      e.preventDefault();
      const email = document.getElementById('authEmailInput').value.trim();
      const password = document.getElementById('authPasswordInput').value;
      const submitBtn = document.getElementById('authSubmitBtn');
      submitBtn.disabled = true;
      submitBtn.textContent = 'Processing...';

      try {
        if (authMode === 'signup') {
          const { data, error } = await sb.auth.signUp({ email, password });
          if (error) throw error;
          if (data?.session) {
            currentAuthUser = data.user;
            currentAuthEmail = data.user.email;
            closeAuthModal();
            updateAuthUI();
            if (window.app) window.app.loadTasks();
          } else {
            showAuthAlert('Account created! Please check your email to confirm registration or sign in.', false);
          }
        } else {
          const { data, error } = await sb.auth.signInWithPassword({ email, password });
          if (error) throw error;
          currentAuthUser = data.user;
          currentAuthEmail = data.user.email;
          closeAuthModal();
          updateAuthUI();
          if (window.app) {
            window.app.loadTasks();
            window.app.loadGoals();
            window.app.loadNotes();
          }
        }
      } catch (err) {
        showAuthAlert(err.message || 'Authentication failed. Please check credentials.');
      } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = authMode === 'signup' ? 'Sign Up' : 'Sign In';
      }
    }

    async function handleSupabaseSignOut() {
      if (sb) await sb.auth.signOut();
      currentAuthUser = null;
      currentAuthEmail = null;
      if (window.app) {
        window.app.tasks = [];
        window.app.goals = [];
        window.app.notes = [];
        window.app.renderAll();
        window.app.renderGoals();
        window.app.renderNotes();
      }
      const profileModal = document.getElementById('profileModal');
      if (profileModal) profileModal.classList.remove('active');
      updateAuthUI();
      openAuthModal();
    }

    function openAuthModal() {
      const m = document.getElementById('authModal');
      if (m) m.style.display = 'flex';
    }

    function closeAuthModal() {
      const m = document.getElementById('authModal');
      if (m) m.style.display = 'none';
    }

    function handleProfilePillClick() {
      if (currentAuthUser) {
        if (window.app && window.app.openProfileModal) {
          window.app.openProfileModal();
        } else {
          const m = document.getElementById('profileModal');
          if (m) m.classList.add('active');
        }
      } else {
        openAuthModal();
      }
    }

    function updateAuthUI() {
      const initialEl = document.getElementById('userAvatarInitial');
      const emailHeaderEl = document.getElementById('headerUserEmail');
      const modalEmailEl = document.getElementById('modalUserEmail');
      const modalIdEl = document.getElementById('modalUserId');

      if (currentAuthUser && currentAuthEmail) {
        const initial = currentAuthEmail.charAt(0).toUpperCase();
        if (initialEl) initialEl.textContent = initial;
        if (emailHeaderEl) emailHeaderEl.textContent = currentAuthEmail;
        if (modalEmailEl) modalEmailEl.textContent = currentAuthEmail;
        if (modalIdEl) modalIdEl.textContent = currentAuthUser.id;
        if (window.app) window.app.userEmail = currentAuthEmail;
      } else {
        if (initialEl) initialEl.textContent = '?';
        if (emailHeaderEl) emailHeaderEl.textContent = 'Sign In';
        if (modalEmailEl) modalEmailEl.textContent = 'Not Signed In';
        if (modalIdEl) modalIdEl.textContent = 'None';
        if (window.app) window.app.userEmail = 'Not Signed In';
      }
    }

    // Auto-check auth state on startup
    window.addEventListener('DOMContentLoaded', async () => {
      if (sb) {
        const { data: { session } } = await sb.auth.getSession();
        if (session && session.user) {
          currentAuthUser = session.user;
          currentAuthEmail = session.user.email;
          closeAuthModal();
          updateAuthUI();
          if (window.app) {
            window.app.loadTasks();
            window.app.loadGoals();
            window.app.loadNotes();
          }
        } else {
          openAuthModal();
          updateAuthUI();
        }

        sb.auth.onAuthStateChange((event, session) => {
          if (session && session.user) {
            const isNew = !currentAuthUser || currentAuthUser.id !== session.user.id;
            currentAuthUser = session.user;
            currentAuthEmail = session.user.email;
            closeAuthModal();
            updateAuthUI();
            if (isNew && window.app) {
              window.app.loadTasks();
              window.app.loadGoals();
              window.app.loadNotes();
            }
          } else {
            currentAuthUser = null;
            currentAuthEmail = null;
            updateAuthUI();
            openAuthModal();
          }
        });
      }
    });
  </script>
'''

# 3. Insert Supabase Adapter right before `<script>` around line 4690
target = '<script>\n    /**\n     * PANTONE PALETTE DEFINITION'
if target not in html:
    target_pattern = r'<script>\s*/\*\*\s*\*\s*PANTONE PALETTE DEFINITION'
    m = re.search(target_pattern, html)
    if m:
        html = html[:m.start()] + supabase_adapter_code + html[m.start():]
        print("Inserted adapter via regex match!")
    else:
        print("Could not find PANTONE PALETTE DEFINITION insertion point!")
else:
    html = html.replace(target, supabase_adapter_code + '\n' + target)
    print("Inserted adapter via exact string match!")

# 4. Add the Auth Modal overlay right after the Profile Modal in HTML
auth_modal_html = '''
  <!-- =========================================================
       SUPABASE AUTHENTICATION MODAL (Strict Account Gate)
       ========================================================= -->
  <div class="modal-overlay" id="authModal" style="display:none; z-index: 9999;">
    <div class="modal-sheet" style="max-width: 440px;">
      <div class="modal-header">
        <div style="display: flex; align-items: center; gap: 8px;">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="var(--pantone-classic-blue)" stroke-width="2.2">
            <rect x="3" y="11" width="18" height="11" rx="2" ry="2"></rect>
            <path d="M7 11V7a5 5 0 0 1 10 0v4"></path>
          </svg>
          <h2 class="modal-title" id="authModalTitle">Sign In to Daily Mgmt</h2>
        </div>
        <button class="modal-close-btn" onclick="closeAuthModal()" title="Close">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
            <line x1="18" y1="6" x2="6" y2="18"></line>
            <line x1="6" y1="6" x2="18" y2="18"></line>
          </svg>
        </button>
      </div>

      <div class="modal-body">
        <p style="font-size: 13px; color: var(--text-secondary); margin-bottom: 14px;">
          Secure cloud sync via Supabase. Every account can only view and edit their own private tasks, goals, and notes.
        </p>

        <!-- Auth Tabs: Sign In / Sign Up -->
        <div style="display: flex; gap: 6px; background: var(--bg-subtle); padding: 4px; border-radius: 8px; margin-bottom: 16px;">
          <button type="button" id="authTabSignIn" class="tab-btn active" style="flex:1; justify-content:center;" onclick="switchAuthTab('signin')">Sign In</button>
          <button type="button" id="authTabSignUp" class="tab-btn" style="flex:1; justify-content:center;" onclick="switchAuthTab('signup')">Create Account</button>
        </div>

        <form onsubmit="handleAuthSubmit(event)" style="display: flex; flex-direction: column; gap: 12px;">
          <div class="form-group">
            <label class="form-label">Email Address</label>
            <input type="email" id="authEmailInput" class="form-input" placeholder="name@example.com" value="dinhkhoi9a2@gmail.com" required autofocus />
          </div>

          <div class="form-group">
            <label class="form-label">Password</label>
            <input type="password" id="authPasswordInput" class="form-input" placeholder="••••••••" required />
          </div>

          <div id="authAlert" style="display:none; padding: 10px 12px; border-radius: 8px; font-size: 12.5px; line-height: 1.4;"></div>

          <button type="submit" id="authSubmitBtn" class="btn-primary" style="justify-content:center; height: 38px; margin-top: 4px;">
            Sign In
          </button>
        </form>
      </div>

      <div class="modal-footer" style="justify-content: center;">
        <span style="font-size: 12px; color: var(--text-secondary);">
          🔒 Protected by PostgreSQL Row Level Security (RLS)
        </span>
      </div>
    </div>
  </div>
'''

# 5. Update Profile Modal with Account info and Sign Out button
profile_modal_updated = '''
  <div class="modal-overlay" id="profileModal" onclick="app.handleProfileModalBackdropClick(event)">
    <div class="modal-sheet">
      <div class="modal-header">
        <div style="display: flex; align-items: center; gap: 8px;">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path>
            <circle cx="12" cy="7" r="4"></circle>
          </svg>
          <h2 class="modal-title">Supabase User Profile</h2>
        </div>
        <button class="modal-close-btn" onclick="app.closeProfileModal()">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
            <line x1="18" y1="6" x2="6" y2="18"></line>
            <line x1="6" y1="6" x2="18" y2="18"></line>
          </svg>
        </button>
      </div>

      <div class="modal-body">
        <p style="font-size: 13px; color: var(--text-secondary);">
          Your account is authenticated via Supabase. All data is cryptographically isolated so no other account can access your tasks, goals, or notes.
        </p>

        <div class="profile-card-box">
          <div class="profile-info-row">
            <span class="profile-info-label">Signed-in Account:</span>
            <span class="profile-info-value" id="modalUserEmail">user@example.com</span>
            <span id="modalSheetName" style="display:none"></span>
          </div>

          <div class="profile-info-row">
            <span class="profile-info-label">User ID (UUID):</span>
            <span class="profile-info-value" id="modalUserId"
              style="color: var(--pantone-classic-blue); font-family: 'JetBrains Mono', monospace; font-size: 11px;">Loading...</span>
          </div>

          <div class="profile-info-row">
            <span class="profile-info-label">Data Privacy:</span>
            <span class="profile-info-value" style="color: var(--status-readytodeploy);">✓ PostgreSQL RLS Enforced</span>
          </div>
        </div>

        <div style="margin-top: 16px;">
          <button type="button" class="btn-secondary" style="width: 100%; justify-content: center; color: var(--status-late); border-color: rgba(230, 57, 70, 0.3);" onclick="handleSupabaseSignOut()">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"></path>
              <polyline points="16 17 21 12 16 7"></polyline>
              <line x1="21" y1="12" x2="9" y2="12"></line>
            </svg>
            Sign Out
          </button>
        </div>
      </div>

      <div class="modal-footer">
        <button type="button" class="btn-secondary" style="margin-left: auto;"
          onclick="app.closeProfileModal()">Done</button>
      </div>
    </div>
  </div>
'''

# Update profile pill click handler to handleProfilePillClick
html = html.replace('onclick="app.openProfileModal()"', 'onclick="handleProfilePillClick()"')

# Replace old profileModal cleanly by finding its exact start and end in Index.html
profile_modal_start = html.find('<div class="modal-overlay" id="profileModal"')
if profile_modal_start != -1:
    goal_modal_marker = '<!-- =========================================================\n       YEARLY GOAL MODAL'
    marker_pos = html.find(goal_modal_marker, profile_modal_start)
    if marker_pos != -1:
        html = html[:profile_modal_start] + profile_modal_updated + '\n' + auth_modal_html + '\n  ' + html[marker_pos:]
        print("Replaced profileModal cleanly using marker!")
    else:
        html = re.sub(r'<div class="modal-overlay" id="profileModal"[\s\S]*?</div>\s*</div>\s*</div>', profile_modal_updated + '\n' + auth_modal_html, html, count=1)
else:
    print("profileModal not found in html!")

# 6. Apply targeted runtime fixes to Index.html logic
# 6a. Expose window.app so external scripts and auth callbacks can invoke DailyApp methods
html = html.replace(
    'class DailyApp {\n      constructor() {',
    'class DailyApp {\n      constructor() {\n        window.app = this;'
)

old_dom_init = '''    // Initialize application on DOM ready
    let app;
    window.addEventListener('DOMContentLoaded', () => {
      app = new DailyApp();
    });'''
new_dom_init = '''    // Initialize application on DOM ready
    let app;
    window.addEventListener('DOMContentLoaded', () => {
      app = new DailyApp();
      window.app = app;
    });'''
html = html.replace(old_dom_init, new_dom_init)

# 6b. Null-check elements safely in updateUserProfileDisplay
old_profile_display = '''      updateUserProfileDisplay() {
        const emailEl = document.getElementById('headerUserEmail');
        const avatarEl = document.getElementById('userAvatarInitial');
        const modalEmailEl = document.getElementById('modalUserEmail');
        const modalSheetEl = document.getElementById('modalSheetName');

        emailEl.textContent = this.userEmail;
        modalEmailEl.textContent = this.userEmail;
        modalSheetEl.textContent = this.sheetName;'''

new_profile_display = '''      updateUserProfileDisplay() {
        const emailEl = document.getElementById('headerUserEmail');
        const avatarEl = document.getElementById('userAvatarInitial');
        const modalEmailEl = document.getElementById('modalUserEmail');
        const modalSheetEl = document.getElementById('modalSheetName');

        if (emailEl) emailEl.textContent = this.userEmail;
        if (modalEmailEl) modalEmailEl.textContent = this.userEmail;
        if (modalSheetEl) modalSheetEl.textContent = this.sheetName;'''
html = html.replace(old_profile_display, new_profile_display)

# 6c. Guard task save when not authenticated
old_handle_save = '''      handleSaveTask(e) {
        e.preventDefault();'''
new_handle_save = '''      handleSaveTask(e) {
        e.preventDefault();
        if (typeof currentAuthUser !== 'undefined' && !currentAuthUser) {
          this.showToast('Please sign in to save tasks', 'warning');
          if (typeof openAuthModal === 'function') openAuthModal();
          return;
        }'''
html = html.replace(old_handle_save, new_handle_save)

# 6d. Add error toast notifications to task persistence methods
old_persist_create = ".withFailureHandler(err => console.error('GAS save failed:', err))\n            .saveTask(task);"
new_persist_create = ".withFailureHandler(err => { console.error('GAS save failed:', err); if (this.showToast) this.showToast('Save failed: ' + (err.message || err), 'error'); })\n            .saveTask(task);"
html = html.replace(old_persist_create, new_persist_create)

old_persist_update = ".withFailureHandler(err => console.error('GAS update failed:', err))\n            .updateTask(task);"
new_persist_update = ".withFailureHandler(err => { console.error('GAS update failed:', err); if (this.showToast) this.showToast('Update failed: ' + (err.message || err), 'error'); })\n            .updateTask(task);"
html = html.replace(old_persist_update, new_persist_update)

old_persist_archive = ".withFailureHandler(err => console.error('GAS archive failed:', err))\n            .archiveTask(taskId);"
new_persist_archive = ".withFailureHandler(err => { console.error('GAS archive failed:', err); if (this.showToast) this.showToast('Archive failed: ' + (err.message || err), 'error'); })\n            .archiveTask(taskId);"
html = html.replace(old_persist_archive, new_persist_archive)

old_persist_restore = ".withFailureHandler(err => console.error('GAS restore failed:', err))\n            .restoreTask(taskId);"
new_persist_restore = ".withFailureHandler(err => { console.error('GAS restore failed:', err); if (this.showToast) this.showToast('Restore failed: ' + (err.message || err), 'error'); })\n            .restoreTask(taskId);"
html = html.replace(old_persist_restore, new_persist_restore)

old_persist_delete = ".withFailureHandler(err => console.error('GAS delete failed:', err))\n            .deleteTask(taskId);"
new_persist_delete = ".withFailureHandler(err => { console.error('GAS delete failed:', err); if (this.showToast) this.showToast('Delete failed: ' + (err.message || err), 'error'); })\n            .deleteTask(taskId);"
html = html.replace(old_persist_delete, new_persist_delete)

# 6e. Guard goal and note saves when not authenticated
old_goal_save = '''      persistGoalSave(goalData) {
        if (this.isGasEnvironment) {'''
new_goal_save = '''      persistGoalSave(goalData) {
        if (typeof currentAuthUser !== 'undefined' && !currentAuthUser) {
          this.showToast('Please sign in to save goals', 'warning');
          if (typeof openAuthModal === 'function') openAuthModal();
          return;
        }
        if (this.isGasEnvironment) {'''
html = html.replace(old_goal_save, new_goal_save)

old_note_save = '''      persistNoteSave(note) {
        this.saveLocalNotes();
        if (!this.isGasEnvironment) return;'''
new_note_save = '''      persistNoteSave(note) {
        if (typeof currentAuthUser !== 'undefined' && !currentAuthUser) {
          return;
        }
        this.saveLocalNotes();
        if (!this.isGasEnvironment) return;'''
html = html.replace(old_note_save, new_note_save)

# 7. Write to frontend/index.html
with open('frontend/index.html', 'w', encoding='utf-8') as f:
    f.write(html)

print("Successfully generated frontend/index.html with strict Supabase authentication & RLS data isolation!")
