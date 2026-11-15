import React, { useState, useEffect } from 'react';
import { supabase } from './lib/supabase';
import { useAuth } from './context/AuthContext';
import { CheckSquare, Target, FileText, Sun, Moon, LogIn, LogOut, CheckCircle2, RefreshCw } from 'lucide-react';
import { TasksView } from './components/tasks/TasksView';
import { GoalsView } from './components/goals/GoalsView';
import { NotesView } from './components/notes/NotesView';
import { AuthModal } from './components/auth/AuthModal';

export const App = () => {
  const { user, signOut, enterAsGuest } = useAuth();
  const [activeTab, setActiveTab] = useState('tasks'); // 'tasks' | 'goals' | 'notes'
  const [theme, setTheme] = useState(localStorage.getItem('theme') || 'light');
  const [authModalOpen, setAuthModalOpen] = useState(false);

  // App Data State
  const [tasks, setTasks] = useState([]);
  const [goals, setGoals] = useState([]);
  const [notes, setNotes] = useState([]);
  const [loading, setLoading] = useState(true);

  // Initialize theme
  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
    localStorage.setItem('theme', theme);
  }, [theme]);

  // If not logged in, auto-enter as guest with pre-imported email for zero friction
  useEffect(() => {
    if (!user) {
      enterAsGuest('dinhkhoi9a2@gmail.com');
    }
  }, [user]);

  // Load data from Supabase
  const loadData = async () => {
    setLoading(true);
    try {
      // 1. Fetch Tasks
      const { data: tasksData, error: tasksErr } = await supabase
        .from('tasks')
        .select('*')
        .order('created_at', { ascending: false });

      if (tasksErr) console.error('Error fetching tasks:', tasksErr);
      else setTasks(tasksData || []);

      // 2. Fetch Goals
      const { data: goalsData, error: goalsErr } = await supabase
        .from('yearly_goals')
        .select('*')
        .order('created_at', { ascending: false });

      if (goalsErr) console.error('Error fetching goals:', goalsErr);
      else setGoals(goalsData || []);

      // 3. Fetch Notes
      const { data: notesData, error: notesErr } = await supabase
        .from('notes')
        .select('*')
        .order('updated_at', { ascending: false });

      if (notesErr) console.error('Error fetching notes:', notesErr);
      else setNotes(notesData || []);
    } catch (err) {
      console.error('Data load exception:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [user]);

  // Toggle Theme
  const toggleTheme = () => {
    setTheme(prev => (prev === 'light' ? 'dark' : 'light'));
  };

  // --- Task Handlers ---
  const handleSaveTask = async (taskData) => {
    // Optimistic local update
    setTasks(prev => {
      const idx = prev.findIndex(t => t.id === taskData.id);
      if (idx >= 0) {
        const next = [...prev];
        next[idx] = { ...next[idx], ...taskData, updated_at: new Date().toISOString() };
        return next;
      }
      return [{ ...taskData, user_email: user?.email || 'dinhkhoi9a2@gmail.com', created_at: new Date().toISOString() }, ...prev];
    });

    const payload = {
      ...taskData,
      user_email: user?.email || 'dinhkhoi9a2@gmail.com',
      updated_at: new Date().toISOString()
    };
    await supabase.from('tasks').upsert(payload);
  };

  const handleToggleTaskStatus = async (task) => {
    const newStatus = task.status === 'Done' ? 'Pending' : 'Done';
    const doneAt = newStatus === 'Done' ? new Date().toISOString() : null;

    setTasks(prev => prev.map(t => t.id === task.id ? { ...t, status: newStatus, done_at: doneAt } : t));

    await supabase.from('tasks').update({
      status: newStatus,
      done_at: doneAt,
      updated_at: new Date().toISOString()
    }).eq('id', task.id);
  };

  const handleDeleteTask = async (id) => {
    if (!confirm('Are you sure you want to delete this task?')) return;
    setTasks(prev => prev.filter(t => t.id !== id));
    await supabase.from('tasks').delete().eq('id', id);
  };

  // --- Goal Handlers ---
  const handleSaveGoal = async (goalData) => {
    setGoals(prev => {
      const idx = prev.findIndex(g => g.id === goalData.id);
      if (idx >= 0) {
        const next = [...prev];
        next[idx] = { ...next[idx], ...goalData, updated_at: new Date().toISOString() };
        return next;
      }
      return [{ ...goalData, user_email: user?.email || 'dinhkhoi9a2@gmail.com', created_at: new Date().toISOString() }, ...prev];
    });

    const payload = {
      ...goalData,
      user_email: user?.email || 'dinhkhoi9a2@gmail.com',
      updated_at: new Date().toISOString()
    };
    await supabase.from('yearly_goals').upsert(payload);
  };

  const handleUpdateMilestones = async (goalId, milestones, progress) => {
    setGoals(prev => prev.map(g => g.id === goalId ? { ...g, milestones, progress } : g));
    await supabase.from('yearly_goals').update({
      milestones,
      progress,
      updated_at: new Date().toISOString()
    }).eq('id', goalId);
  };

  const handleDeleteGoal = async (id) => {
    if (!confirm('Are you sure you want to delete this goal?')) return;
    setGoals(prev => prev.filter(g => g.id !== id));
    await supabase.from('yearly_goals').delete().eq('id', id);
  };

  // --- Note Handlers ---
  const handleSaveNote = async (noteData) => {
    setNotes(prev => {
      const idx = prev.findIndex(n => n.id === noteData.id);
      if (idx >= 0) {
        const next = [...prev];
        next[idx] = { ...next[idx], ...noteData, updated_at: new Date().toISOString() };
        return next;
      }
      return [{ ...noteData, user_email: user?.email || 'dinhkhoi9a2@gmail.com', created_at: new Date().toISOString() }, ...prev];
    });

    const payload = {
      ...noteData,
      user_email: user?.email || 'dinhkhoi9a2@gmail.com',
      updated_at: new Date().toISOString()
    };
    await supabase.from('notes').upsert(payload);
  };

  const handleDeleteNote = async (id) => {
    if (!confirm('Are you sure you want to delete this note?')) return;
    setNotes(prev => prev.filter(n => n.id !== id));
    await supabase.from('notes').delete().eq('id', id);
  };

  return (
    <div className="app-container">
      {/* Sidebar */}
      <aside className="sidebar">
        <div className="brand-section">
          <div className="brand-icon">
            <CheckCircle2 size={22} />
          </div>
          <div>
            <div className="brand-title">Daily Mgmt</div>
            <div className="brand-subtitle">Apple Design & Supabase</div>
          </div>
        </div>

        <nav className="nav-menu">
          <button
            className={`nav-item ${activeTab === 'tasks' ? 'active' : ''}`}
            onClick={() => setActiveTab('tasks')}
          >
            <CheckSquare size={18} />
            <span>Tasks</span>
            <span className="nav-badge">{tasks.filter(t => t.status !== 'Done' && !t.is_archived).length}</span>
          </button>

          <button
            className={`nav-item ${activeTab === 'goals' ? 'active' : ''}`}
            onClick={() => setActiveTab('goals')}
          >
            <Target size={18} />
            <span>Yearly Goals</span>
            <span className="nav-badge">{goals.length}</span>
          </button>

          <button
            className={`nav-item ${activeTab === 'notes' ? 'active' : ''}`}
            onClick={() => setActiveTab('notes')}
          >
            <FileText size={18} />
            <span>Notes</span>
            <span className="nav-badge">{notes.filter(n => !n.is_archived).length}</span>
          </button>
        </nav>

        {/* User Profile */}
        <div className="user-profile">
          <div className="user-info">
            <div className="avatar">
              {(user?.email || 'K')[0].toUpperCase()}
            </div>
            <div className="user-email" title={user?.email || 'Guest'}>
              {user?.email || 'Guest User'}
            </div>
          </div>

          <button
            className="icon-btn"
            style={{ width: '28px', height: '28px' }}
            onClick={() => (user ? signOut() : setAuthModalOpen(true))}
            title={user ? 'Sign Out' : 'Sign In'}
          >
            {user ? <LogOut size={13} /> : <LogIn size={13} />}
          </button>
        </div>
      </aside>

      {/* Main Content Area */}
      <main className="main-content">
        <header className="top-bar">
          <div className="page-title-box">
            <h1>
              {activeTab === 'tasks' && 'Tasks & Eisenhower Matrix'}
              {activeTab === 'goals' && 'Yearly Personal Goals'}
              {activeTab === 'notes' && 'Notes & Knowledge Base'}
            </h1>
            <p>
              {activeTab === 'tasks' && 'Prioritize urgent vs important tasks with Pantone accents'}
              {activeTab === 'goals' && 'Track yearly milestones directly linked to your task pool'}
              {activeTab === 'notes' && 'Rich memos, bookmarks, and cross-item references'}
            </p>
          </div>

          <div className="top-actions">
            <button className="icon-btn" onClick={loadData} title="Refresh data">
              <RefreshCw size={16} className={loading ? 'spin' : ''} />
            </button>

            <button className="icon-btn" onClick={toggleTheme} title="Toggle Dark/Light Mode">
              {theme === 'light' ? <Moon size={16} /> : <Sun size={16} />}
            </button>

            {!user && (
              <button className="btn-secondary" onClick={() => setAuthModalOpen(true)}>
                <LogIn size={14} /> Sign In
              </button>
            )}
          </div>
        </header>

        <div className="page-body">
          {activeTab === 'tasks' && (
            <TasksView
              tasks={tasks}
              onSaveTask={handleSaveTask}
              onDeleteTask={handleDeleteTask}
              onToggleStatus={handleToggleTaskStatus}
            />
          )}

          {activeTab === 'goals' && (
            <GoalsView
              goals={goals}
              allTasks={tasks}
              onSaveGoal={handleSaveGoal}
              onDeleteGoal={handleDeleteGoal}
              onUpdateMilestones={handleUpdateMilestones}
            />
          )}

          {activeTab === 'notes' && (
            <NotesView
              notes={notes}
              allTasks={tasks}
              onSaveNote={handleSaveNote}
              onDeleteNote={handleDeleteNote}
            />
          )}
        </div>
      </main>

      {/* Auth Modal */}
      <AuthModal isOpen={authModalOpen} onClose={() => setAuthModalOpen(false)} />
    </div>
  );
};
export default App;
