import React, { useState } from 'react';
import { Plus, CheckCircle, Circle, Clock, Tag, Calendar, LayoutGrid, List, Search, Trash2, Edit2 } from 'lucide-react';
import { TaskModal } from './TaskModal';

export const TasksView = ({ tasks, onSaveTask, onDeleteTask, onToggleStatus }) => {
  const [viewMode, setViewMode] = useState('matrix'); // 'matrix' | 'list'
  const [search, setSearch] = useState('');
  const [activeTaskModal, setActiveTaskModal] = useState(false);
  const [editingTask, setEditingTask] = useState(null);

  const filteredTasks = tasks.filter(t => {
    if (t.is_archived) return false;
    const matchSearch = t.title.toLowerCase().includes(search.toLowerCase()) ||
                        (t.description && t.description.toLowerCase().includes(search.toLowerCase())) ||
                        (t.label && t.label.toLowerCase().includes(search.toLowerCase()));
    return matchSearch;
  });

  const quadrants = [
    { id: 'Q1', title: 'Q1: Do First', desc: 'Urgent & Important (Crises, Deadlines)', badgeClass: 'q1-badge' },
    { id: 'Q2', title: 'Q2: Schedule', desc: 'Important, Not Urgent (Growth, Strategy)', badgeClass: 'q2-badge' },
    { id: 'Q3', title: 'Q3: Delegate', desc: 'Urgent, Not Important (Interruptions)', badgeClass: 'q3-badge' },
    { id: 'Q4', title: 'Q4: Eliminate', desc: 'Not Urgent & Not Important (Trivial)', badgeClass: 'q4-badge' },
  ];

  const handleEdit = (task) => {
    setEditingTask(task);
    setActiveTaskModal(true);
  };

  const handleNew = () => {
    setEditingTask(null);
    setActiveTaskModal(true);
  };

  return (
    <div>
      {/* Top Controls */}
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '16px', marginBottom: '24px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <div className="view-tabs" style={{ marginBottom: 0 }}>
            <button
              className={`view-tab ${viewMode === 'matrix' ? 'active' : ''}`}
              onClick={() => setViewMode('matrix')}
            >
              <LayoutGrid size={15} /> Matrix
            </button>
            <button
              className={`view-tab ${viewMode === 'list' ? 'active' : ''}`}
              onClick={() => setViewMode('list')}
            >
              <List size={15} /> List
            </button>
          </div>

          <div style={{ position: 'relative', width: '240px' }}>
            <input
              type="text"
              placeholder="Search tasks or labels..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="form-input"
              style={{ paddingLeft: '34px', height: '36px', fontSize: '13px' }}
            />
            <Search size={15} color="var(--text-muted)" style={{ position: 'absolute', left: '10px', top: '10px' }} />
          </div>
        </div>

        <button className="btn-primary" onClick={handleNew}>
          <Plus size={16} /> New Task
        </button>
      </div>

      {/* Eisenhower Matrix View */}
      {viewMode === 'matrix' ? (
        <div className="matrix-grid">
          {quadrants.map(q => {
            const qTasks = filteredTasks.filter(t => (t.priority || 'Q2') === q.id);
            return (
              <div key={q.id} className="matrix-quadrant">
                <div className="quadrant-header">
                  <div className="quadrant-title-group">
                    <span className={`q-badge ${q.badgeClass}`}>{q.id}</span>
                    <div>
                      <div className="quadrant-title">{q.title}</div>
                      <div className="quadrant-desc">{q.desc}</div>
                    </div>
                  </div>
                  <span style={{ fontSize: '12px', fontWeight: 700, color: 'var(--text-muted)' }}>
                    {qTasks.length}
                  </span>
                </div>

                <div className="quadrant-tasks">
                  {qTasks.length === 0 ? (
                    <div style={{ textAlign: 'center', padding: '32px 16px', color: 'var(--text-muted)', fontSize: '13px' }}>
                      No tasks in this quadrant
                    </div>
                  ) : (
                    qTasks.map(t => (
                      <TaskCard
                        key={t.id}
                        task={t}
                        onToggle={() => onToggleStatus(t)}
                        onEdit={() => handleEdit(t)}
                        onDelete={() => onDeleteTask(t.id)}
                      />
                    ))
                  )}
                </div>
              </div>
            );
          })}
        </div>
      ) : (
        /* List View */
        <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
          {filteredTasks.length === 0 ? (
            <div style={{ textAlign: 'center', padding: '48px', color: 'var(--text-muted)' }}>
              No tasks match your criteria
            </div>
          ) : (
            filteredTasks.map(t => (
              <TaskCard
                key={t.id}
                task={t}
                onToggle={() => onToggleStatus(t)}
                onEdit={() => handleEdit(t)}
                onDelete={() => onDeleteTask(t.id)}
              />
            ))
          )}
        </div>
      )}

      {/* Task Modal */}
      <TaskModal
        isOpen={activeTaskModal}
        onClose={() => setActiveTaskModal(false)}
        task={editingTask}
        onSave={onSaveTask}
      />
    </div>
  );
};

const TaskCard = ({ task, onToggle, onEdit, onDelete }) => {
  const isCompleted = task.status === 'Done';

  return (
    <div className="task-card" onClick={onEdit}>
      <div className="task-card-header">
        <button
          type="button"
          className={`task-check ${isCompleted ? 'checked' : ''}`}
          onClick={(e) => {
            e.stopPropagation();
            onToggle();
          }}
        >
          {isCompleted ? <CheckCircle size={18} /> : <Circle size={18} />}
        </button>

        <span className={`task-title ${isCompleted ? 'completed' : ''}`}>
          {task.title}
        </span>

        <div style={{ display: 'flex', gap: '4px', marginLeft: 'auto' }} onClick={(e) => e.stopPropagation()}>
          <button className="icon-btn" style={{ width: '28px', height: '28px' }} onClick={onEdit}>
            <Edit2 size={13} />
          </button>
          <button className="icon-btn" style={{ width: '28px', height: '28px' }} onClick={onDelete}>
            <Trash2 size={13} />
          </button>
        </div>
      </div>

      {task.description && (
        <div className="task-desc-preview" dangerouslySetInnerHTML={{ __html: task.description.replace(/<[^>]*>?/gm, ' ') }} />
      )}

      <div className="task-meta">
        {task.due_date && (
          <span className="meta-tag due-tag">
            <Calendar size={12} /> {task.due_date}
          </span>
        )}
        {task.label && (
          <span
            className="meta-tag"
            style={{
              backgroundColor: `${task.label_color || '#0F4C81'}15`,
              color: task.label_color || 'var(--pantone-classic-blue)'
            }}
          >
            <Tag size={11} /> {task.label}
          </span>
        )}
        {task.images && task.images.length > 0 && (
          <span className="meta-tag" style={{ background: 'var(--bg-subtle)' }}>
            📎 {task.images.length}
          </span>
        )}
      </div>
    </div>
  );
};
