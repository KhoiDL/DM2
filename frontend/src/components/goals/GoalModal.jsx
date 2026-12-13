import React, { useState, useEffect } from 'react';
import { X, Plus, Trash2, Link as LinkIcon, CheckCircle2, Circle } from 'lucide-react';

const CATEGORIES = ['Career', 'Health', 'Learning', 'Finance', 'Personal', 'Projects'];
const GOAL_COLORS = ['#0071e3', '#009B77', '#FF6F61', '#5F4B8B', '#D97706', '#E24B4B'];

export const GoalModal = ({ isOpen, onClose, onSave, goal = null, allTasks = [] }) => {
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [category, setCategory] = useState('Learning');
  const [color, setColor] = useState('#0071e3');
  const [year, setYear] = useState(2026);
  const [deadline, setDeadline] = useState('');
  const [milestones, setMilestones] = useState([]);
  const [newMilestoneText, setNewMilestoneText] = useState('');
  const [selectedTaskId, setSelectedTaskId] = useState('');

  useEffect(() => {
    if (goal) {
      setTitle(goal.title || '');
      setDescription(goal.description || '');
      setCategory(goal.category || 'Learning');
      setColor(goal.color || '#0071e3');
      setYear(goal.year || 2026);
      setDeadline(goal.deadline || '');
      setMilestones(Array.isArray(goal.milestones) ? goal.milestones : []);
    } else {
      setTitle('');
      setDescription('');
      setCategory('Learning');
      setColor('#0071e3');
      setYear(2026);
      setDeadline('2026-12-31');
      setMilestones([]);
    }
  }, [goal, isOpen]);

  if (!isOpen) return null;

  const handleAddMilestone = () => {
    if (!newMilestoneText.trim()) return;
    const item = {
      text: newMilestoneText.trim(),
      done: false,
      taskId: selectedTaskId || null
    };
    setMilestones(prev => [...prev, item]);
    setNewMilestoneText('');
    setSelectedTaskId('');
  };

  const handleRemoveMilestone = (idx) => {
    setMilestones(prev => prev.filter((_, i) => i !== idx));
  };

  const handleToggleManual = (idx) => {
    setMilestones(prev => prev.map((m, i) => {
      if (i === idx && !m.taskId) {
        return { ...m, done: !m.done };
      }
      return m;
    }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!title.trim()) return;

    // Calculate progress based on milestones
    let progress = 0;
    if (milestones.length > 0) {
      const completedCount = milestones.filter(m => {
        if (m.taskId) {
          const linked = allTasks.find(t => t.id === m.taskId);
          return linked?.status === 'Done';
        }
        return !!m.done;
      }).length;
      progress = Math.round((completedCount / milestones.length) * 100);
    }

    onSave({
      id: goal?.id || `goal_${Math.random().toString(36).substring(2, 11)}`,
      title: title.trim(),
      description,
      category,
      color,
      year: parseInt(year, 10),
      deadline: deadline || null,
      progress,
      milestones,
    });
    onClose();
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-card" style={{ maxWidth: '640px' }} onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>{goal ? 'Edit Yearly Goal' : 'New Yearly Goal'}</h2>
          <button className="icon-btn" onClick={onClose}><X size={18} /></button>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="modal-body">
            <div className="form-group">
              <label className="form-label">Goal Title</label>
              <input
                type="text"
                required
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="e.g. Master React & Supabase, Run a Marathon"
                className="form-input"
                autoFocus
              />
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '14px' }}>
              <div className="form-group">
                <label className="form-label">Category</label>
                <select
                  value={category}
                  onChange={(e) => setCategory(e.target.value)}
                  className="form-select"
                >
                  {CATEGORIES.map(cat => (
                    <option key={cat} value={cat}>{cat}</option>
                  ))}
                </select>
              </div>

              <div className="form-group">
                <label className="form-label">Year</label>
                <input
                  type="number"
                  value={year}
                  onChange={(e) => setYear(e.target.value)}
                  className="form-input"
                />
              </div>

              <div className="form-group">
                <label className="form-label">Target Deadline</label>
                <input
                  type="date"
                  value={deadline}
                  onChange={(e) => setDeadline(e.target.value)}
                  className="form-input"
                />
              </div>
            </div>

            <div className="form-group">
              <label className="form-label">Accent Color</label>
              <div style={{ display: 'flex', gap: '8px' }}>
                {GOAL_COLORS.map(c => (
                  <div
                    key={c}
                    onClick={() => setColor(c)}
                    style={{
                      width: '28px',
                      height: '28px',
                      borderRadius: '50%',
                      backgroundColor: c,
                      cursor: 'pointer',
                      border: color === c ? '2.5px solid var(--text-primary)' : '2px solid transparent'
                    }}
                  />
                ))}
              </div>
            </div>

            <div className="form-group">
              <label className="form-label">Description / Motivation</label>
              <textarea
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="Why is this goal important to you?"
                className="form-textarea"
                rows={2}
              />
            </div>

            {/* Milestones & Task Linking */}
            <div className="form-group" style={{ borderTop: '1px solid var(--border-light)', paddingTop: '16px' }}>
              <label className="form-label">Milestones & Task Pool Integration</label>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', marginBottom: '12px' }}>
                {milestones.length === 0 ? (
                  <div style={{ fontSize: '13px', color: 'var(--text-muted)', fontStyle: 'italic' }}>
                    No milestones added yet. Add step-by-step milestones below.
                  </div>
                ) : (
                  milestones.map((m, idx) => {
                    const linkedTask = m.taskId ? allTasks.find(t => t.id === m.taskId) : null;
                    const isDone = linkedTask ? linkedTask.status === 'Done' : m.done;

                    return (
                      <div
                        key={idx}
                        style={{
                          display: 'flex',
                          alignItems: 'center',
                          gap: '10px',
                          background: 'var(--bg-primary)',
                          padding: '8px 12px',
                          borderRadius: '8px',
                          border: '1px solid var(--border-light)'
                        }}
                      >
                        <button
                          type="button"
                          onClick={() => handleToggleManual(idx)}
                          disabled={!!m.taskId}
                          style={{ cursor: m.taskId ? 'default' : 'pointer', color: isDone ? 'var(--pantone-emerald)' : 'var(--text-muted)' }}
                        >
                          {isDone ? <CheckCircle2 size={18} /> : <Circle size={18} />}
                        </button>

                        <span style={{ fontSize: '13.5px', textDecoration: isDone ? 'line-through' : 'none', flex: 1 }}>
                          {m.text}
                        </span>

                        {linkedTask && (
                          <span style={{ fontSize: '11px', background: 'var(--q2-bg)', color: 'var(--pantone-indigo)', padding: '2px 8px', borderRadius: '4px', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '4px' }}>
                            <LinkIcon size={11} /> Linked to: {linkedTask.title} ({linkedTask.status})
                          </span>
                        )}

                        <button
                          type="button"
                          className="icon-btn"
                          style={{ width: '26px', height: '26px' }}
                          onClick={() => handleRemoveMilestone(idx)}
                        >
                          <Trash2 size={13} />
                        </button>
                      </div>
                    );
                  })
                )}
              </div>

              {/* Add Milestone Form */}
              <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', background: 'var(--bg-subtle)', padding: '12px', borderRadius: '10px' }}>
                <input
                  type="text"
                  placeholder="Milestone description..."
                  value={newMilestoneText}
                  onChange={(e) => setNewMilestoneText(e.target.value)}
                  className="form-input"
                  style={{ background: 'var(--bg-secondary)' }}
                />

                <div style={{ display: 'flex', gap: '8px' }}>
                  <select
                    value={selectedTaskId}
                    onChange={(e) => setSelectedTaskId(e.target.value)}
                    className="form-select"
                    style={{ background: 'var(--bg-secondary)', flex: 1 }}
                  >
                    <option value="">(Optional) Link to Task from Pool...</option>
                    {allTasks.map(t => (
                      <option key={t.id} value={t.id}>Task: {t.title} [{t.status}]</option>
                    ))}
                  </select>

                  <button
                    type="button"
                    onClick={handleAddMilestone}
                    className="btn-secondary"
                    style={{ whiteSpace: 'nowrap' }}
                  >
                    <Plus size={14} /> Add Milestone
                  </button>
                </div>
              </div>
            </div>
          </div>

          <div className="modal-footer">
            <button type="button" className="btn-secondary" onClick={onClose}>Cancel</button>
            <button type="submit" className="btn-primary">Save Goal</button>
          </div>
        </form>
      </div>
    </div>
  );
};
