import React, { useState } from 'react';
import { Plus, Pin, Folder, Search, Trash2, Edit2, ExternalLink, Bookmark, FileText } from 'lucide-react';
import { NoteModal } from './NoteModal';

export const NotesView = ({ notes, allTasks, onSaveNote, onDeleteNote }) => {
  const [selectedFolder, setSelectedFolder] = useState('All');
  const [search, setSearch] = useState('');
  const [activeNoteModal, setActiveNoteModal] = useState(false);
  const [editingNote, setEditingNote] = useState(null);

  const folders = ['All', ...new Set(notes.map(n => n.folder || 'Notes'))];

  const filteredNotes = notes.filter(n => {
    if (n.is_archived) return false;
    const matchFolder = selectedFolder === 'All' || (n.folder || 'Notes') === selectedFolder;
    const matchSearch = n.title.toLowerCase().includes(search.toLowerCase()) ||
                        (n.body && n.body.toLowerCase().includes(search.toLowerCase()));
    return matchFolder && matchSearch;
  });

  const pinnedNotes = filteredNotes.filter(n => n.is_pinned);
  const regularNotes = filteredNotes.filter(n => !n.is_pinned);

  const handleEdit = (note) => {
    setEditingNote(note);
    setActiveNoteModal(true);
  };

  const handleNew = () => {
    setEditingNote(null);
    setActiveNoteModal(true);
  };

  return (
    <div className="notes-layout">
      {/* Sidebar Folders */}
      <div className="folders-panel">
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '14px', paddingBottom: '10px', borderBottom: '1px solid var(--border-light)' }}>
          <Folder size={18} color="var(--pantone-indigo)" />
          <h3 style={{ fontSize: '14px', fontWeight: 700 }}>Folders</h3>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
          {folders.map(f => {
            const count = f === 'All'
              ? notes.filter(n => !n.is_archived).length
              : notes.filter(n => !n.is_archived && (n.folder || 'Notes') === f).length;

            return (
              <button
                key={f}
                className={`folder-btn ${selectedFolder === f ? 'active' : ''}`}
                onClick={() => setSelectedFolder(f)}
              >
                <span>{f}</span>
                <span style={{ fontSize: '11px', opacity: 0.7 }}>{count}</span>
              </button>
            );
          })}
        </div>
      </div>

      {/* Notes Main Content */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
        {/* Controls */}
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '12px' }}>
          <div style={{ position: 'relative', width: '280px' }}>
            <input
              type="text"
              placeholder="Search notes..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="form-input"
              style={{ paddingLeft: '34px', height: '38px', fontSize: '13px' }}
            />
            <Search size={15} color="var(--text-muted)" style={{ position: 'absolute', left: '10px', top: '11px' }} />
          </div>

          <button className="btn-primary" onClick={handleNew}>
            <Plus size={16} /> New Note
          </button>
        </div>

        {/* Pinned Section */}
        {pinnedNotes.length > 0 && (
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '12px', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: '10px' }}>
              <Pin size={13} /> Pinned Notes
            </div>
            <div className="notes-grid">
              {pinnedNotes.map(n => (
                <NoteCard key={n.id} note={n} onEdit={() => handleEdit(n)} onDelete={() => onDeleteNote(n.id)} />
              ))}
            </div>
          </div>
        )}

        {/* Regular Notes */}
        <div>
          {pinnedNotes.length > 0 && (
            <div style={{ fontSize: '12px', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: '10px' }}>
              All Notes
            </div>
          )}

          {regularNotes.length === 0 && pinnedNotes.length === 0 ? (
            <div style={{ textAlign: 'center', padding: '60px 20px', background: 'var(--bg-secondary)', borderRadius: '16px', border: '1px solid var(--border-light)' }}>
              <FileText size={36} color="var(--text-muted)" style={{ margin: '0 auto 10px auto' }} />
              <p style={{ color: 'var(--text-muted)', fontSize: '14px' }}>No notes found in this folder</p>
              <button className="btn-primary" onClick={handleNew} style={{ marginTop: '12px' }}>
                Create First Note
              </button>
            </div>
          ) : (
            <div className="notes-grid">
              {regularNotes.map(n => (
                <NoteCard key={n.id} note={n} onEdit={() => handleEdit(n)} onDelete={() => onDeleteNote(n.id)} />
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Note Modal */}
      <NoteModal
        isOpen={activeNoteModal}
        onClose={() => setActiveNoteModal(false)}
        note={editingNote}
        allNotes={notes}
        allTasks={allTasks}
        onSave={onSaveNote}
      />
    </div>
  );
};

const NoteCard = ({ note, onEdit, onDelete }) => {
  const bookmarks = Array.isArray(note.bookmarks) ? note.bookmarks : [];

  return (
    <div
      className="note-card"
      style={{ backgroundColor: note.color || '#FFF9E6' }}
      onClick={onEdit}
    >
      <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', gap: '8px' }}>
        <h4 className="note-title">{note.title}</h4>
        <div style={{ display: 'flex', alignItems: 'center', gap: '2px' }} onClick={(e) => e.stopPropagation()}>
          {note.is_pinned && <Pin size={14} color="var(--pantone-indigo)" fill="currentColor" />}
          <button className="icon-btn" style={{ width: '26px', height: '26px' }} onClick={onDelete}>
            <Trash2 size={12} />
          </button>
        </div>
      </div>

      {note.body && (
        <div
          className="note-body-preview"
          dangerouslySetInnerHTML={{ __html: note.body.replace(/<img[^>]*>/g, '[Image]') }}
        />
      )}

      {/* Bookmarks preview */}
      {bookmarks.length > 0 && (
        <div style={{ marginTop: 'auto', paddingTop: '8px', borderTop: '1px solid rgba(0,0,0,0.06)', display: 'flex', flexDirection: 'column', gap: '4px' }}>
          {bookmarks.slice(0, 2).map((b, i) => (
            <a
              key={i}
              href={b.url}
              target="_blank"
              rel="noreferrer"
              onClick={(e) => e.stopPropagation()}
              style={{ display: 'flex', alignItems: 'center', gap: '4px', fontSize: '11px', color: '#2563EB', textDecoration: 'none' }}
            >
              <ExternalLink size={10} />
              <span style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{b.title || b.url}</span>
            </a>
          ))}
          {bookmarks.length > 2 && (
            <span style={{ fontSize: '10px', color: '#64748B' }}>+{bookmarks.length - 2} more bookmarks</span>
          )}
        </div>
      )}

      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginTop: '6px', fontSize: '11px', color: '#64748B' }}>
        <span>{note.folder || 'Notes'}</span>
        <span>{new Date(note.updated_at || note.created_at).toLocaleDateString()}</span>
      </div>
    </div>
  );
};
