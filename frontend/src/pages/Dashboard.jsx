import { useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  CircleAlert,
  Github,
  GitPullRequest,
  LogOut,
  Plus,
  RefreshCw,
  Search,
  ShieldCheck,
  Trash2,
} from 'lucide-react';

import {
  deleteRepository as removeRepository,
  getPullRequests,
  getRepositories,
  getReview,
} from '../api.js';

import ConnectRepositoryModal from '../components/ConnectRepositoryModal.jsx';
import StatusBadge from '../components/StatusBadge.jsx';

function mapReviewToStatus(review) {
  if (!review) {
    return {
      status: 'progress',
      badge: 'Pending review',
    };
  }

  const findings = review.findings ?? [];

  if (findings.length === 0) {
    return {
      status: 'good',
      badge: 'Looks good',
    };
  }

  return {
    status: 'issues',
    badge: `${findings.length} ${
      findings.length === 1 ? 'issue' : 'issues'
    } found`,
  };
}

export default function Dashboard({ onLogout }) {
  const navigate = useNavigate();

  const [repositories, setRepositories] = useState([]);
  const [pullRequests, setPullRequests] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [search, setSearch] = useState('');
  const [showConnectModal, setShowConnectModal] = useState(false);
  const [refreshKey, setRefreshKey] = useState(0);

  useEffect(() => {
    async function loadDashboard() {
      setLoading(true);
      setError('');

      try {
        const repos = await getRepositories();
        setRepositories(repos);

        const groups = await Promise.all(
          repos.map(async (repo) => {
            const prs = await getPullRequests(repo.github_repo_id);

            return Promise.all(
              prs.map(async (pr) => {
                let review = null;

                try {
                  review = await getReview(
                    repo.github_repo_id,
                    pr.github_pr_number
                  );
                } catch {
                  review = null;
                }

                return {
                  ...pr,
                  githubRepoId: repo.github_repo_id,
                  repoName: repo.name,
                  repoFullName: repo.full_name,
                  review,
                  ...mapReviewToStatus(review),
                };
              })
            );
          })
        );

        setPullRequests(groups.flat());
      } catch (dashboardError) {
        setError(dashboardError.message || 'Failed to load dashboard');
      } finally {
        setLoading(false);
      }
    }

    loadDashboard();
  }, [refreshKey]);

  const reviewedPullRequests = pullRequests.filter((pr) => Boolean(pr.review));

  const issuesFlagged = reviewedPullRequests.reduce(
    (total, pr) => total + (pr.review?.findings?.length ?? 0),
    0
  );

  const filteredPullRequests = useMemo(() => {
    const term = search.trim().toLowerCase();

    if (!term) {
      return pullRequests;
    }

    return pullRequests.filter((pr) =>
      [pr.title, pr.repoName, pr.repoFullName, pr.author]
        .filter(Boolean)
        .some((value) => value.toLowerCase().includes(term))
    );
  }, [pullRequests, search]);

  async function handleDeleteRepository(repository) {
    const confirmed = window.confirm(
      `Stop watching ${repository.full_name}?`
    );

    if (!confirmed) {
      return;
    }

    try {
      await removeRepository(repository.github_repo_id);
      setRefreshKey((value) => value + 1);
    } catch (deleteError) {
      setError(deleteError.message || 'Unable to remove repository');
    }
  }

  function handleConnected() {
    setShowConnectModal(false);
    setRefreshKey((value) => value + 1);
  }

  return (
    <main className="page-shell">
      <header className="topbar">
        <div>
          <div className="brand-row">
            <div className="brand-mark">RB</div>
            <h1>Repo Buddy</h1>
          </div>

          <p>
            Watching {repositories.length}{' '}
            {repositories.length === 1 ? 'repository' : 'repositories'}
          </p>
        </div>

        <div className="topbar-actions">
          <button
            type="button"
            className="secondary-button"
            onClick={() => setRefreshKey((value) => value + 1)}
          >
            <RefreshCw size={16} />
            Refresh
          </button>

          <button
            type="button"
            className="connect-button"
            onClick={() => setShowConnectModal(true)}
          >
            <Plus size={18} />
            Connect repository
          </button>

          <button
            type="button"
            className="icon-button"
            onClick={onLogout}
            aria-label="Sign out"
            title="Sign out"
          >
            <LogOut size={18} />
          </button>
        </div>
      </header>

      <section className="stats-grid">
        <div className="stat">
          <span>PRs reviewed</span>
          <strong>{reviewedPullRequests.length}</strong>
        </div>

        <div className="stat">
          <span>Issues flagged</span>
          <strong>{issuesFlagged}</strong>
        </div>

        <div className="stat">
          <span>PRs tracked</span>
          <strong>{pullRequests.length}</strong>
        </div>
      </section>

      <section className="panel">
        <div className="section-heading dashboard-heading">
          <div>
            <h2>Recent pull requests</h2>
            <p>Latest activity across your watched repositories</p>
          </div>

          <div className="search-box">
            <Search size={15} />
            <input
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Search pull requests"
            />
          </div>
        </div>

        {loading && (
          <div className="state-card neutral">
            <RefreshCw size={20} />
            Loading dashboard…
          </div>
        )}

        {error && !loading && (
          <div className="state-card error">
            <CircleAlert size={20} />
            {error}
          </div>
        )}

        {!loading && !error && pullRequests.length === 0 && (
          <div className="onboarding-state">
            <div className="onboarding-icon">
              <GitPullRequest size={24} />
            </div>

            <h3>No pull requests yet</h3>
            <p>
              Connect a repository. Repo Buddy will display pull requests here
              after GitHub webhook events are received.
            </p>

            {repositories.length === 0 && (
              <button
                type="button"
                className="primary-button"
                onClick={() => setShowConnectModal(true)}
              >
                <Plus size={17} />
                Connect your first repository
              </button>
            )}
          </div>
        )}

        {!loading &&
          !error &&
          pullRequests.length > 0 &&
          filteredPullRequests.length === 0 && (
            <div className="state-card neutral">
              No pull requests match “{search}”.
            </div>
          )}

        {!loading && !error && filteredPullRequests.length > 0 && (
          <div className="pr-list">
            {filteredPullRequests.map((pr) => (
              <button
                type="button"
                key={`${pr.githubRepoId}-${pr.github_pr_number}`}
                className="pr-row"
                onClick={() =>
                  navigate(
                    `/repositories/${pr.githubRepoId}/pull-requests/${pr.github_pr_number}`
                  )
                }
              >
                <div className="pr-icon">
                  <GitPullRequest size={19} />
                </div>

                <div className="pr-copy">
                  <div className="pr-title">{pr.title}</div>
                  <div className="pr-meta">
                    {pr.repoFullName} · PR #{pr.github_pr_number} · {pr.author}
                  </div>
                </div>

                <StatusBadge status={pr.status}>{pr.badge}</StatusBadge>
              </button>
            ))}
          </div>
        )}
      </section>

      <section className="panel repositories-panel">
        <div className="section-heading">
          <div>
            <h2>Watched repositories</h2>
            <p>Repositories currently connected to Repo Buddy</p>
          </div>
        </div>

        {repositories.length === 0 ? (
          <div className="repository-empty">No repositories connected.</div>
        ) : (
          <div className="repository-grid">
            {repositories.map((repository) => {
              const repoPrs = pullRequests.filter(
                (pr) => pr.githubRepoId === repository.github_repo_id
              );

              return (
                <article className="repository-card" key={repository.id}>
                  <div className="repository-card-top">
                    <div className="repo-icon">
                      <Github size={18} />
                    </div>

                    <button
                      type="button"
                      className="icon-button subtle danger-hover"
                      onClick={() => handleDeleteRepository(repository)}
                      aria-label={`Remove ${repository.full_name}`}
                    >
                      <Trash2 size={16} />
                    </button>
                  </div>

                  <h3>{repository.name}</h3>
                  <p>{repository.owner}</p>

                  <div className="repository-meta">
                    <span>
                      <GitPullRequest size={14} />
                      {repoPrs.length} PRs
                    </span>

                    <span>
                      <ShieldCheck size={14} />
                      Watching
                    </span>
                  </div>
                </article>
              );
            })}
          </div>
        )}
      </section>

      {showConnectModal && (
        <ConnectRepositoryModal
          onClose={() => setShowConnectModal(false)}
          onConnected={handleConnected}
        />
      )}
    </main>
  );
}
