import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import {
  ArrowLeft,
  CheckCircle2,
  CircleAlert,
  CircleCheck,
  ExternalLink,
  GitBranch,
  Lightbulb,
  RefreshCw,
  TriangleAlert,
} from 'lucide-react';

import { getPullRequests, getRepository, getReview } from '../api.js';
import StatusBadge from '../components/StatusBadge.jsx';

function mapReviewToStatus(review) {
  if (!review) {
    return { status: 'progress', badge: 'Pending review' };
  }

  const findings = review.findings ?? [];

  if (findings.length === 0) {
    return { status: 'good', badge: 'Looks good' };
  }

  return {
    status: 'issues',
    badge: `${findings.length} ${
      findings.length === 1 ? 'issue' : 'issues'
    } found`,
  };
}

function FindingIcon({ type }) {
  const normalized = (type || '').toLowerCase();

  if (normalized === 'bug') {
    return <TriangleAlert size={18} />;
  }

  if (normalized.includes('test')) {
    return <CheckCircle2 size={18} />;
  }

  if (normalized === 'suggestion' || normalized === 'style') {
    return <Lightbulb size={18} />;
  }

  return <CircleAlert size={18} />;
}

export default function ReviewDetail() {
  const { githubRepoId, prNumber } = useParams();

  const [repository, setRepository] = useState(null);
  const [pullRequest, setPullRequest] = useState(null);
  const [review, setReview] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    async function loadReviewPage() {
      setLoading(true);
      setError('');

      try {
        const [repo, prs] = await Promise.all([
          getRepository(githubRepoId),
          getPullRequests(githubRepoId),
        ]);

        const pr = prs.find(
          (item) => item.github_pr_number === Number(prNumber)
        );

        if (!pr) {
          throw new Error('Pull request not found');
        }

        const reviewData = await getReview(githubRepoId, prNumber);

        setRepository(repo);
        setPullRequest(pr);
        setReview(reviewData);
      } catch (reviewError) {
        setError(reviewError.message || 'Failed to load pull request');
      } finally {
        setLoading(false);
      }
    }

    loadReviewPage();
  }, [githubRepoId, prNumber]);

  if (loading) {
    return (
      <main className="page-shell detail-shell">
        <div className="state-card neutral">
          <RefreshCw size={20} />
          Loading review…
        </div>
      </main>
    );
  }

  if (error || !repository || !pullRequest) {
    return (
      <main className="page-shell detail-shell">
        <div className="detail-nav">
          <Link to="/" className="back-link">
            <ArrowLeft size={17} />
            Back to dashboard
          </Link>
        </div>

        <div className="state-card error">
          <CircleAlert size={20} />
          {error || 'Pull request not found.'}
        </div>
      </main>
    );
  }

  const reviewStatus = mapReviewToStatus(review);
  const findings = review?.findings ?? [];
  const githubUrl = `https://github.com/${repository.full_name}/pull/${pullRequest.github_pr_number}`;

  return (
    <main className="page-shell detail-shell">
      <div className="detail-nav">
        <Link to="/" className="back-link">
          <ArrowLeft size={17} />
          Back to dashboard
        </Link>

        <a
          className="github-button"
          href={githubUrl}
          target="_blank"
          rel="noreferrer"
        >
          <ExternalLink size={16} />
          View on GitHub
        </a>
      </div>

      <section className="review-hero">
        <div className="review-kicker">
          {repository.full_name} · PR #{pullRequest.github_pr_number}
        </div>

        <div className="review-title-row">
          <div>
            <h1>{pullRequest.title}</h1>
            <p>Opened by {pullRequest.author}</p>
          </div>

          <StatusBadge status={reviewStatus.status}>
            {reviewStatus.badge}
          </StatusBadge>
        </div>

        <div className="branch-row">
          <span>
            <GitBranch size={14} />
            {pullRequest.base_branch}
          </span>

          <span>←</span>

          <span>
            <GitBranch size={14} />
            {pullRequest.head_branch}
          </span>

          <span className="sha">{pullRequest.head_sha?.slice(0, 7)}</span>
        </div>
      </section>

      {!review ? (
        <section className="summary-card pending-card">
          <div className="pending-icon">
            <RefreshCw size={20} />
          </div>

          <div>
            <div className="summary-label">Review pending</div>
            <p>
              Repo Buddy has this pull request, but there is no persisted AI
              review for its current head SHA yet.
            </p>
          </div>
        </section>
      ) : (
        <>
          <section className="summary-card">
            <div className="summary-label">AI summary</div>
            <p>
              {review.summary ||
                'Repo Buddy did not generate a summary for this review.'}
            </p>
          </section>

          <section className="findings-section">
            <div className="section-heading">
              <div>
                <h2>Findings</h2>
                <p>
                  {findings.length
                    ? `${findings.length} items need attention`
                    : 'No actionable issues found'}
                </p>
              </div>

              {review.model_name && (
                <span className="model-label">
                  Reviewed by {review.model_name}
                </span>
              )}
            </div>

            {findings.length === 0 ? (
              <div className="empty-state">
                <CircleCheck size={22} />

                <div>
                  <strong>Looks good</strong>
                  <span>
                    No material issues were identified in this review.
                  </span>
                </div>
              </div>
            ) : (
              <div className="finding-list">
                {findings.map((finding, index) => (
                  <article
                    className="finding-card"
                    key={
                      finding.id ??
                      `${finding.file_path}-${finding.line_number}-${index}`
                    }
                  >
                    <div className="finding-icon">
                      <FindingIcon type={finding.category} />
                    </div>

                    <div className="finding-body">
                      <div className="finding-topline">
                        <div>
                          <span className="finding-type">
                            {finding.title || finding.category}
                          </span>

                          <span
                            className={`severity ${(
                              finding.severity || 'low'
                            ).toLowerCase()}`}
                          >
                            {finding.severity}
                          </span>
                        </div>

                        {finding.file_path && (
                          <code>
                            {finding.file_path}
                            {finding.line_number
                              ? `:${finding.line_number}`
                              : ''}
                          </code>
                        )}
                      </div>

                      <p>{finding.message}</p>

                      {finding.suggestion && (
                        <div className="suggestion-box">
                          <strong>Suggested fix</strong>
                          <p>{finding.suggestion}</p>
                        </div>
                      )}
                    </div>
                  </article>
                ))}
              </div>
            )}
          </section>
        </>
      )}
    </main>
  );
}
