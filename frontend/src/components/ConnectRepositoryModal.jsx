import { useState } from 'react';
import { CircleAlert, Github, X } from 'lucide-react';
import { connectRepository } from '../api.js';

function normalizeRepositoryPath(value) {
  return value
    .trim()
    .replace(/^https?:\/\/github\.com\//, '')
    .replace(/\.git$/, '')
    .replace(/^\/+|\/+$/g, '');
}

export default function ConnectRepositoryModal({ onClose, onConnected }) {
  const [repositoryPath, setRepositoryPath] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  async function handleSubmit(event) {
    event.preventDefault();
    setError('');

    const normalized = normalizeRepositoryPath(repositoryPath);
    const [owner, name, ...rest] = normalized.split('/');

    if (!owner || !name || rest.length > 0) {
      setError('Enter owner/repository or paste a GitHub repository URL.');
      return;
    }

    setLoading(true);

    try {
      await connectRepository(owner, name);
      onConnected();
    } catch (connectError) {
      setError(connectError.message || 'Unable to connect repository');
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="modal-backdrop" onMouseDown={onClose}>
      <section
        className="modal-card"
        onMouseDown={(event) => event.stopPropagation()}
      >
        <div className="modal-heading">
          <div>
            <h2>Connect repository</h2>
            <p>
              Add a GitHub repository that Repo Buddy should watch for pull
              request activity.
            </p>
          </div>

          <button
            type="button"
            className="icon-button"
            onClick={onClose}
            aria-label="Close"
          >
            <X size={18} />
          </button>
        </div>

        <form className="connect-form" onSubmit={handleSubmit}>
          <label>
            GitHub repository
            <div className="input-with-icon">
              <Github size={17} />
              <input
                autoFocus
                required
                value={repositoryPath}
                onChange={(event) => setRepositoryPath(event.target.value)}
                placeholder="owner/repository"
              />
            </div>
          </label>

          {error && (
            <div className="form-error">
              <CircleAlert size={16} />
              <span>{error}</span>
            </div>
          )}

          <div className="modal-actions">
            <button type="button" className="secondary-button" onClick={onClose}>
              Cancel
            </button>

            <button type="submit" className="primary-button" disabled={loading}>
              {loading ? 'Connecting…' : 'Connect repository'}
            </button>
          </div>
        </form>
      </section>
    </div>
  );
}
