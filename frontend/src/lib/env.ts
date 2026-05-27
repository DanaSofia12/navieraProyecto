export function getApiBaseUrl(): string {
  const url = import.meta.env.VITE_API_URL ?? import.meta.env.VITE_API_BASE_URL;
  if (!url || typeof url !== 'string') {
    return 'http://localhost:8000';
  }
  return url.replace(/\/$/, '');
}
