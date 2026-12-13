import React, { useState } from 'react';
import { Plus, Target, CheckCircle2, Circle, Calendar, Link as LinkIcon, Trash2, Edit2, TrendingUp } from 'lucide-react';
import { GoalModal } from './GoalModal';

export const GoalsView = ({ goals, allTasks, onSaveGoal, onDeleteGoal, onUpdateMilestones }) => {
  const [selectedYear, setSelectedYear] = useState(2026);
  const [activeGoalModal, setActiveGoalModal] = useState(false);
  const [editingGoal, setEditingGoal] = useState(null);

  const filteredGoals = goals.filter(g => (g.year || 2026) === Number(selectedYear));

  // Compute live progress for a goal based on milestones and task statuses
  const calculateProgress = (goal) => {
    const milestones = Array.isArray(goal.milestones) ? goal.milestones : [];
    if (milestones.length === 0) return goal.progress || 0;

    let completed = 0;
    milestones.forEach(m => {
      if (m.taskId) {
        const task = allTasks.find(t => t.id === m.taskId);
        if (task && task.status === 'Done') completed++;
      } else if (m.done) {
        completed++;
      }
    });

    return Math.round((completed / milestones.length) * 100);
  };

  const handleToggleMilestone = (goal, milestoneIdx) => {
    const milestones = [...(goal.milestones || [])];
    const target = milestones[milestoneIdx];
    if (!target) return;

    if (target.taskId) {
      alert(`This milestone is linked to Task "${target.text}". Mark the task as "Done" in the Tasks tab to complete this milestone.`);
      return;
    }

    target.done = !target.done;
    const newProgress = calculateProgress({ ...goal, milestones });
    onUpdateMilestones(goal.id, milestones, newProgress);
  };

  const handleEdit = (goal) => {
    setEditingGoal(goal);
    setActiveGoalModal(true);
  };

  const handleNew = () => {
    setEditingGoal(null);
    setActiveGoalModal(true);
  };

  return (
    <div>
      {/* Top Controls */}
      <div className="goals-header">
        <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Target size={22} color="var(--pantone-indigo)" />
            <h2 style={{ fontSize: '18px', fontWeight: 700 }}>Yearly Personal Goals</h2>
          </div>

          <select
            value={selectedYear}
            onChange={(e) => setSelectedYear(e.target.value)}
            className="form-select"
            style={{ padding: '6px 12px', fontWeight: 700, fontSize: '14px' }}
          >
            <option value="2025">Year 2025</option>
            <option value="2026">Year 2026</option>
            <option value="2027">Year 2027</option>
          </select>
        </div>

        <button className="btn-primary" onClick={handleNew}>
          <Plus size={16} /> New Goal
        </button>
      </div>

      {/* Goals Grid */}
      {filteredGoals.length === 0 ? (
        <div style={{ textAlign: 'center', padding: '64px 20px', background: 'var(--bg-secondary)', borderRadius: '16px', border: '1px solid var(--border-light)' }}>
          <Target size={40} color="var(--text-muted)" style={{ margin: '0 auto 12px auto' }} />
          <h3 style={{ fontSize: '16px', fontWeight: 600 }}>No goals for {selectedYear} yet</h3>
          <p style={{ color: 'var(--text-muted)', fontSize: '13px', marginTop: '4px' }}>
            Set a yearly goal and break it down into actionable milestones linked to your tasks.
          </p>
          <button className="btn-primary" onClick={handleNew} style={{ marginTop: '16px' }}>
            Create First Goal
          </button>
        </div>
      ) : (
        <div className="goals-grid">
          {filteredGoals.map(goal => {
            const progress = calculateProgress(goal);
            const milestones = Array.isArray(goal.milestones) ? goal.milestones : [];

            return (
              <div key={goal.id} className="goal-card">
                <div className="goal-color-bar" style={{ backgroundColor: goal.color || 'var(--pantone-indigo)' }} />
                
                <div className="goal-card-top">
                  <span className="goal-category">{goal.category || 'General'}</span>
                  <div style={{ display: 'flex', gap: '4px' }}>
                    <button className="icon-btn" style={{ width: '28px', height: '28px' }} onClick={() => handleEdit(goal)}>
                      <Edit2 size={13} />
                    </button>
                    <button className="icon-btn" style={{ width: '28px', height: '28px' }} onClick={() => onDeleteGoal(goal.id)}>
                      <Trash2 size={13} />
                    </button>
                  </div>
                </div>

                <div>
                  <h3 className="goal-title">{goal.title}</h3>
                  {goal.description && <p className="goal-desc">{goal.description}</p>}
                </div>

                {/* Progress Bar */}
                <div className="progress-container">
                  <div className="progress-info">
                    <span style={{ display: 'flex', alignItems: 'center', gap: '4px', color: 'var(--text-secondary)' }}>
                      <TrendingUp size={14} /> Progress
                    </span>
                    <span style={{ fontWeight: 700, color: goal.color || 'var(--pantone-indigo)' }}>
                      {progress}%
                    </span>
                  </div>
                  <div className="progress-track">
                    <div
                      className="progress-fill"
                      style={{
                        width: `${progress}%`,
                        backgroundColor: goal.color || 'var(--pantone-indigo)'
                      }}
                    />
                  </div>
                </div>

                {/* Milestones List */}
                <div className="milestones-box">
                  <div className="milestones-title">
                    Milestones ({milestones.filter(m => {
                      if (m.taskId) {
                        const t = allTasks.find(item => item.id === m.taskId);
                        return t?.status === 'Done';
                      }
                      return m.done;
                    }).length}/{milestones.length})
                  </div>

                  <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                    {milestones.length === 0 ? (
                      <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>No milestones specified</span>
                    ) : (
                      milestones.map((m, idx) => {
                        const linkedTask = m.taskId ? allTasks.find(t => t.id === m.taskId) : null;
                        const isDone = linkedTask ? linkedTask.status === 'Done' : !!m.done;

                        return (
                          <div
                            key={idx}
                            className={`milestone-item ${isDone ? 'done' : ''}`}
                            onClick={() => handleToggleMilestone(goal, idx)}
                            style={{ cursor: m.taskId ? 'default' : 'pointer' }}
                          >
                            <span style={{ color: isDone ? 'var(--pantone-emerald)' : 'var(--text-muted)' }}>
                              {isDone ? <CheckCircle2 size={16} /> : <Circle size={16} />}
                            </span>
                            <span style={{ flex: 1, fontSize: '13px' }}>{m.text}</span>

                            {linkedTask && (
                              <span className="milestone-task-link" title={`Linked task status: ${linkedTask.status}`}>
                                <LinkIcon size={10} /> Task: {linkedTask.status}
                              </span>
                            )}
                          </div>
                        );
                      })
                    )}
                  </div>
                </div>

                {goal.deadline && (
                  <div style={{ marginTop: 'auto', paddingTop: '10px', display: 'flex', alignItems: 'center', gap: '6px', fontSize: '12px', color: 'var(--text-muted)' }}>
                    <Calendar size={13} /> Target: {goal.deadline}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}

      {/* Goal Modal */}
      <GoalModal
        isOpen={activeGoalModal}
        onClose={() => setActiveGoalModal(false)}
        goal={editingGoal}
        allTasks={allTasks}
        onSave={onSaveGoal}
      />
    </div>
  );
};
