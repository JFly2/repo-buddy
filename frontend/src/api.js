const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

export const TOKEN_KEY = 'access_token';

export function getToken() {
  return localStorage.getItem(TOKEN_KEY);
}

export function clearToken() {
  localStorage.removeItem(TOKEN_KEY);
}

async function parseError(response) {
  try {
    const body = await response.json();
    return body.detail || `Request failed with status ${response.status}`;
  } catch {
    return `Request failed with status ${response.status}`;
  }
}

export async function apiRequest(path, options = {}) {
  const token = getToken();

  const headers = {
    ...(options.body ? { 'Content-Type': 'application/json' } : {}),
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...(options.headers || {}),
  };

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  });

  if (response.status === 401) {
    clearToken();
    window.dispatchEvent(new Event('repo-buddy-auth-expired'));
  }

  if (!response.ok) {
    throw new Error(await parseError(response));
  }

  if (response.status === 204) {
    return null;
  }

  return response.json();
}

export async function authRequest(path, payload) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    throw new Error(await parseError(response));
  }

  return response.json();
}

export async function login(email, password) {
  const data = await authRequest('/api/auth/login', { email, password });
  localStorage.setItem(TOKEN_KEY, data.access_token);
  return data;
}

export async function register(email, username, password) {
  return authRequest('/api/auth/register', { email, username, password });
}

export async function getRepositories() {
  return apiRequest('/api/repositories');
}

export async function getRepository(githubRepoId) {
  return apiRequest(`/api/repositories/${githubRepoId}`);
}

export async function connectRepository(owner, name) {
  return apiRequest('/api/repositories', {
    method: 'POST',
    body: JSON.stringify({ owner, name }),
  });
}

export async function deleteRepository(githubRepoId) {
  return apiRequest(`/api/repositories/${githubRepoId}`, {
    method: 'DELETE',
  });
}

export async function getPullRequests(githubRepoId) {
  return apiRequest(`/api/repositories/${githubRepoId}/pull-requests`);
}

export async function getReview(githubRepoId, prNumber) {
  try {
    return await apiRequest(
      `/api/repositories/${githubRepoId}/pull-requests/${prNumber}/reviews`
    );
  } catch (error) {
    if (
      error.message?.includes('404') ||
      error.message?.toLowerCase().includes('not found') ||
      error.message?.toLowerCase().includes('does not exist')
    ) {
      return null;
    }

    throw error;
  }
}
