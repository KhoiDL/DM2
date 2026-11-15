import React, { useState, useEffect } from 'react';
import { X, Calendar, Tag, AlertCircle, Upload, Image as ImageIcon, Trash2 } from 'lucide-react';
import { uploadAttachment } from '../../lib/supabase';

const PRIORITY_OPTIONS = [
  { value: 'Q1', label: 'Q1: Urgent & Important', color: 'var(--q1-color)' },
  { value: 'Q2', label: 'Q2: Important, Not Urgent', color: 'var(--q2-color)' },
  { value: 'Q3', label: 'Q3: Urgent, Not Important', color: 'var(--q3-color)' },
  { value: 'Q4', label: 'Q4: Not Urgent, Not Important', color: 'var(--q4-color)' },
];

const PRESET_COLORS = ['#FFBE98', '#5F4B8B', '#0F4C81', '#009B77', '#FF6F61', '#D97706'];

export const TaskModal = ({ isOpen, onClose, onSave, task = null }) => {
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [priority, setPriority] = useState('Q2');
  const [dueDate, setDueDate] = useState('');
  const [label, setLabel] = useState('');
  const [labelColor, setLabelColor] = useState('#0F4C81');
  const [images, setImages] = useState([]);
  const [uploading, setUploading] = useState(false);

  useEffect(() => {
    if (task) {
      setTitle(task.title || '');
      setDescription(task.description || '');
      setPriority(task.priority || 'Q2');
      setDueDate(task.due_date || '');
      setLabel(task.label || '');
      setLabelColor(task.label_color || '#0F4C81');
      setImages(Array.isArray(task.images) ? task.images : []);
    } else {
      setTitle('');
      setDescription('');
      setPriority('Q2');
      setDueDate(new Date().toISOString().split('T')[0]);
      setLabel('');
      setLabelColor('#0F4C81');
      setImages([]);
    }
  }, [task, isOpen]);

  if (!isOpen) return null;

  const handleFileUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploading(true);
    try {
      const publicUrl = await uploadAttachment('task-attachments', file, 'tasks');
      setImages(prev => [...prev, publicUrl]);
    } catch (err) {
      alert('Upload failed: ' + err.message);
    } finally {
      setUploading(false);
    }
  };

  const handleRemoveImage = (index) => {
    setImages(prev => prev.filter((_, i) => i !== index));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!title.trim()) return;

    onSave({
      id: task?.id || `task_${Math.random().toString(36).substring(2, 11)}`,
      title: title.trim(),
      description,
      priority,
      due_date: dueDate || null,
      label,
      label_color: labelColor,
      images,
      status: task?.status || 'Pending',
      is_archived: task?.is_archived || false,
    });
    onClose();
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-card" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>{task ? 'Edit Task' : 'Create New Task'}</h2>
          <button className="icon-btn" onClick={onClose}><X size={18} /></button>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="modal-body">
            <div className="form-group">
              <label className="form-label">Task Title</label>
              <input
                type="text"
                required
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="What needs to be done?"
                className="form-input"
                autoFocus
              />
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
              <div className="form-group">
                <label className="form-label">Priority (Eisenhower)</label>
                <select
                  value={priority}
                  onChange={(e) => setPriority(e.target.value)}
                  className="form-select"
                >
                  {PRIORITY_OPTIONS.map((opt) => (
                    <option key={opt.value} value={opt.value}>{opt.label}</option>
                  ))}
                </select>
              </div>

              <div className="form-group">
                <label className="form-label">Due Date</label>
                <input
                  type="date"
                  value={dueDate}
                  onChange={(e) => setDueDate(e.target.value)}
                  className="form-input"
                />
              </div>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '16px' }}>
              <div className="form-group">
                <label className="form-label">Category / Label</label>
                <input
                  type="text"
                  value={label}
                  onChange={(e) => setLabel(e.target.value)}
                  placeholder="e.g. Box optimization, Personal, IoT"
                  className="form-input"
                />
              </div>

              <div className="form-group">
                <label className="form-label">Color</label>
                <div style={{ display: 'flex', gap: '6px', marginTop: '6px' }}>
                  {PRESET_COLORS.map(c => (
                    <div
                      key={c}
                      onClick={() => setLabelColor(c)}
                      style={{
                        width: '24px',
                        height: '24px',
                        borderRadius: '50%',
                        backgroundColor: c,
                        cursor: 'pointer',
                        border: labelColor === c ? '2px solid var(--text-primary)' : '2px solid transparent'
                      }}
                    />
                  ))}
                </div>
              </div>
            </div>

            <div className="form-group">
              <label className="form-label">Description & Notes</label>
              <textarea
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="Add checklist, notes or details..."
                className="form-textarea"
                rows={4}
              />
            </div>

            <div className="form-group">
              <label className="form-label">Attachments ({images.length})</label>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', marginBottom: '8px' }}>
                {images.map((img, i) => (
                  <div key={i} style={{ position: 'relative', width: '60px', height: '60px', borderRadius: '8px', overflow: 'hidden', border: '1px solid var(--border-light)' }}>
                    <img src={img} alt="Attachment" style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                    <button
                      type="button"
                      onClick={() => handleRemoveImage(i)}
                      style={{ position: 'absolute', top: 2, right: 2, background: 'rgba(0,0,0,0.6)', color: 'white', borderRadius: '50%', padding: '2px', cursor: 'pointer' }}
                    >
                      <Trash2 size={12} />
                    </button>
                  </div>
                ))}
              </div>
              <label className="btn-secondary" style={{ width: 'fit-content', cursor: uploading ? 'not-allowed' : 'pointer' }}>
                <Upload size={14} />
                <span>{uploading ? 'Uploading...' : 'Upload Image to Supabase'}</span>
                <input type="file" accept="image/*" onChange={handleFileUpload} style={{ display: 'none' }} disabled={uploading} />
              </label>
            </div>
          </div>

          <div className="modal-footer">
            <button type="button" className="btn-secondary" onClick={onClose}>Cancel</button>
            <button type="submit" className="btn-primary">Save Task</button>
          </div>
        </form>
      </div>
    </div>
  );
};
