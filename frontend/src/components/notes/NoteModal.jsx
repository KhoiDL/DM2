import React, { useState, useEffect } from 'react';
import { X, Pin, Bookmark, Upload, Trash2, Plus, ExternalLink, Link as LinkIcon } from 'lucide-react';
import { uploadAttachment } from '../../lib/supabase';

const NOTE_COLORS = ['#FFF9E6', '#F0F9FF', '#F0FDF4', '#FEF2F2', '#FAF5FF', '#F8FAFC'];
const DEFAULT_FOLDERS = ['Notes', 'Work', 'Personal', 'Ideas', 'Resources'];

export const NoteModal = ({ isOpen, onClose, onSave, note = null, allNotes = [], allTasks = [] }) => {
  const [title, setTitle] = useState('');
  const [body, setBody] = useState('');
  const [folder, setFolder] = useState('Notes');
  const [color, setColor] = useState('#FFF9E6');
  const [isPinned, setIsPinned] = useState(false);
  const [isBookmark, setIsBookmark] = useState(false);
  const [bookmarks, setBookmarks] = useState([]);
  const [newBmTitle, setNewBmTitle] = useState('');
  const [newBmUrl, setNewBmUrl] = useState('');
  const [linkedTaskIds, setLinkedTaskIds] = useState([]);
  const [uploading, setUploading] = useState(false);

  useEffect(() => {
    if (note) {
      setTitle(note.title || '');
      setBody(note.body || '');
      setFolder(note.folder || 'Notes');
      setColor(note.color || '#FFF9E6');
      setIsPinned(!!note.is_pinned);
      setIsBookmark(!!note.is_bookmark);
      setBookmarks(Array.isArray(note.bookmarks) ? note.bookmarks : []);
      setLinkedTaskIds(Array.isArray(note.linked_task_ids) ? note.linked_task_ids : []);
    } else {
      setTitle('');
      setBody('');
      setFolder('Notes');
      setColor('#FFF9E6');
      setIsPinned(false);
      setIsBookmark(false);
      setBookmarks([]);
      setLinkedTaskIds([]);
    }
  }, [note, isOpen]);

  if (!isOpen) return null;

  const handleImageUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploading(true);
    try {
      const publicUrl = await uploadAttachment('note-attachments', file, 'notes');
      // Append image tag to body
      setBody(prev => prev + `\n<p><img src="${publicUrl}" alt="Note Image" style="max-width:100%; border-radius:8px;" /></p>\n`);
    } catch (err) {
      alert('Upload failed: ' + err.message);
    } finally {
      setUploading(false);
    }
  };

  const handleAddBookmark = () => {
    if (!newBmUrl.trim()) return;
    setBookmarks(prev => [
      ...prev,
      { title: newBmTitle.trim() || new URL(newBmUrl).hostname, url: newBmUrl.trim() }
    ]);
    setNewBmTitle('');
    setNewBmUrl('');
  };

  const handleRemoveBookmark = (idx) => {
    setBookmarks(prev => prev.filter((_, i) => i !== idx));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!title.trim()) return;

    onSave({
      id: note?.id || `note_${Math.random().toString(36).substring(2, 11)}`,
      title: title.trim(),
      body,
      folder,
      color,
      is_pinned: isPinned,
      is_bookmark: isBookmark,
      bookmarks,
      linked_task_ids: linkedTaskIds,
      is_archived: note?.is_archived || false,
    });
    onClose();
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-card" style={{ maxWidth: '680px' }} onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <button
              type="button"
              className="icon-btn"
              onClick={() => setIsPinned(!isPinned)}
              style={{ color: isPinned ? 'var(--pantone-indigo)' : 'var(--text-muted)' }}
              title={isPinned ? 'Pinned' : 'Pin note'}
            >
              <Pin size={16} fill={isPinned ? 'currentColor' : 'none'} />
            </button>
            <h2>{note ? 'Edit Note' : 'New Note'}</h2>
          </div>
          <button className="icon-btn" onClick={onClose}><X size={18} /></button>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="modal-body">
            <div className="form-group">
              <input
                type="text"
                required
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="Note Title..."
                className="form-input"
                style={{ fontSize: '18px', fontWeight: 700 }}
                autoFocus
              />
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '14px' }}>
              <div className="form-group">
                <label className="form-label">Folder</label>
                <select
                  value={folder}
                  onChange={(e) => setFolder(e.target.value)}
                  className="form-select"
                >
                  {DEFAULT_FOLDERS.map(f => (
                    <option key={f} value={f}>{f}</option>
                  ))}
                </select>
              </div>

              <div className="form-group">
                <label className="form-label">Card Background</label>
                <div style={{ display: 'flex', gap: '8px', marginTop: '4px' }}>
                  {NOTE_COLORS.map(c => (
                    <div
                      key={c}
                      onClick={() => setColor(c)}
                      style={{
                        width: '26px',
                        height: '26px',
                        borderRadius: '50%',
                        backgroundColor: c,
                        cursor: 'pointer',
                        border: color === c ? '2.5px solid var(--pantone-classic-blue)' : '1px solid #CBD5E1'
                      }}
                    />
                  ))}
                </div>
              </div>
            </div>

            {/* Note Content */}
            <div className="form-group">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '4px' }}>
                <label className="form-label">Content (Markdown & HTML supported)</label>
                <label style={{ fontSize: '12px', color: 'var(--pantone-indigo)', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '4px' }}>
                  <Upload size={12} /> {uploading ? 'Uploading...' : 'Insert Image'}
                  <input type="file" accept="image/*" onChange={handleImageUpload} style={{ display: 'none' }} disabled={uploading} />
                </label>
              </div>
              <textarea
                value={body}
                onChange={(e) => setBody(e.target.value)}
                placeholder="Write your thoughts, memos, links..."
                className="form-textarea"
                rows={8}
                style={{ fontFamily: 'var(--font-sans)', lineHeight: 1.6 }}
              />
            </div>

            {/* Bookmarks Section */}
            <div className="form-group" style={{ borderTop: '1px solid var(--border-light)', paddingTop: '14px' }}>
              <label className="form-label">Bookmarks & References ({bookmarks.length})</label>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '6px', marginBottom: '10px' }}>
                {bookmarks.map((b, idx) => (
                  <div key={idx} style={{ display: 'flex', alignItems: 'center', gap: '8px', padding: '6px 10px', background: 'var(--bg-primary)', borderRadius: '6px', border: '1px solid var(--border-light)' }}>
                    <ExternalLink size={13} color="var(--pantone-indigo)" />
                    <span style={{ fontSize: '13px', fontWeight: 600 }}>{b.title}</span>
                    <a href={b.url} target="_blank" rel="noreferrer" style={{ fontSize: '12px', color: 'var(--text-muted)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', maxWidth: '280px' }}>
                      {b.url}
                    </a>
                    <button type="button" className="icon-btn" style={{ marginLeft: 'auto', width: '24px', height: '24px' }} onClick={() => handleRemoveBookmark(idx)}>
                      <Trash2 size={12} />
                    </button>
                  </div>
                ))}
              </div>

              <div style={{ display: 'flex', gap: '8px' }}>
                <input
                  type="text"
                  placeholder="Bookmark title (optional)"
                  value={newBmTitle}
                  onChange={(e) => setNewBmTitle(e.target.value)}
                  className="form-input"
                  style={{ flex: 1, fontSize: '13px' }}
                />
                <input
                  type="url"
                  placeholder="https://..."
                  value={newBmUrl}
                  onChange={(e) => setNewBmUrl(e.target.value)}
                  className="form-input"
                  style={{ flex: 2, fontSize: '13px' }}
                />
                <button type="button" onClick={handleAddBookmark} className="btn-secondary" style={{ padding: '6px 12px', fontSize: '13px' }}>
                  <Plus size={14} /> Add
                </button>
              </div>
            </div>

            {/* Task Links */}
            <div className="form-group" style={{ borderTop: '1px solid var(--border-light)', paddingTop: '14px' }}>
              <label className="form-label">Link to Task</label>
              <select
                value=""
                onChange={(e) => {
                  if (e.target.value && !linkedTaskIds.includes(e.target.value)) {
                    setLinkedTaskIds([...linkedTaskIds, e.target.value]);
                  }
                }}
                className="form-select"
              >
                <option value="">Select a task to link...</option>
                {allTasks.map(t => (
                  <option key={t.id} value={t.id}>{t.title}</option>
                ))}
              </select>

              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px', marginTop: '6px' }}>
                {linkedTaskIds.map(tId => {
                  const taskObj = allTasks.find(t => t.id === tId);
                  return (
                    <span key={tId} style={{ display: 'inline-flex', alignItems: 'center', gap: '6px', background: 'var(--q2-bg)', color: 'var(--pantone-indigo)', padding: '3px 8px', borderRadius: '4px', fontSize: '12px', fontWeight: 600 }}>
                      <LinkIcon size={11} /> {taskObj ? taskObj.title : tId}
                      <X size={12} style={{ cursor: 'pointer' }} onClick={() => setLinkedTaskIds(linkedTaskIds.filter(id => id !== tId))} />
                    </span>
                  );
                })}
              </div>
            </div>
          </div>

          <div className="modal-footer">
            <button type="button" className="btn-secondary" onClick={onClose}>Cancel</button>
            <button type="submit" className="btn-primary">Save Note</button>
          </div>
        </form>
      </div>
    </div>
  );
};
