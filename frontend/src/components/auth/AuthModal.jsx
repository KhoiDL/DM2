import React, { useState } from 'react';
import { useAuth } from '../../context/AuthContext';
import { X, Lock, Mail, Sparkles, UserCheck } from 'lucide-react';

export const AuthModal = ({ isOpen, onClose }) => {
  const { signIn, signUp, enterAsGuest } = useAuth();
  const [isSignUp, setIsSignUp] = useState(false);
  const [email, setEmail] = useState('dinhkhoi9a2@gmail.com');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  if (!isOpen) return null;

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      if (isSignUp) {
        await signUp(email, password);
        alert('Check your email for the confirmation link or sign in!');
      } else {
        await signIn(email, password);
      }
      onClose();
    } catch (err) {
      setError(err.message || 'Authentication failed');
    } finally {
      setLoading(false);
    }
  };

  const handleDemoLogin = () => {
    enterAsGuest('dinhkhoi9a2@gmail.com');
    onClose();
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-card" style={{ maxWidth: '420px' }} onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Sparkles size={20} color="var(--pantone-indigo)" />
            <h2>{isSignUp ? 'Create Supabase Account' : 'Sign In to Daily Mgmt'}</h2>
          </div>
          <button className="icon-btn" onClick={onClose}><X size={18} /></button>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="modal-body">
            {error && (
              <div style={{ padding: '10px 14px', borderRadius: '8px', background: 'var(--q1-bg)', color: 'var(--q1-color)', fontSize: '13px' }}>
                {error}
              </div>
            )}

            <div className="form-group">
              <label className="form-label">Email Address</label>
              <div style={{ position: 'relative' }}>
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="form-input"
                  style={{ width: '100%', paddingLeft: '38px' }}
                  placeholder="name@example.com"
                />
                <Mail size={16} color="var(--text-muted)" style={{ position: 'absolute', left: '12px', top: '12px' }} />
              </div>
            </div>

            <div className="form-group">
              <label className="form-label">Password</label>
              <div style={{ position: 'relative' }}>
                <input
                  type="password"
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="form-input"
                  style={{ width: '100%', paddingLeft: '38px' }}
                  placeholder="••••••••"
                />
                <Lock size={16} color="var(--text-muted)" style={{ position: 'absolute', left: '12px', top: '12px' }} />
              </div>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="btn-primary"
              style={{ width: '100%', justifyContent: 'center', marginTop: '6px' }}
            >
              {loading ? 'Processing...' : isSignUp ? 'Sign Up' : 'Sign In'}
            </button>

            <div style={{ textAlign: 'center', margin: '4px 0' }}>
              <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>— or quick test with your dataset —</span>
            </div>

            <button
              type="button"
              onClick={handleDemoLogin}
              className="btn-secondary"
              style={{ width: '100%', justifyContent: 'center', borderColor: 'var(--pantone-indigo)' }}
            >
              <UserCheck size={16} color="var(--pantone-indigo)" />
              Continue as dinhkhoi9a2@gmail.com
            </button>
          </div>

          <div className="modal-footer" style={{ justifyContent: 'center' }}>
            <span style={{ fontSize: '13px', color: 'var(--text-secondary)' }}>
              {isSignUp ? 'Already have an account?' : "Don't have an account?"}{' '}
              <button
                type="button"
                onClick={() => setIsSignUp(!isSignUp)}
                style={{ color: 'var(--pantone-indigo)', fontWeight: 600, cursor: 'pointer' }}
              >
                {isSignUp ? 'Sign In' : 'Create one'}
              </button>
            </span>
          </div>
        </form>
      </div>
    </div>
  );
};
