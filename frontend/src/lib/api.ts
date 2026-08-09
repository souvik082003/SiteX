// SiteX — API Client
// Handles all communication with the FastAPI backend

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

export interface ScanRequest {
  url: string;
}

export interface ScanStatus {
  id: string;
  url: string;
  status: 'pending' | 'scanning' | 'completed' | 'failed';
  progress: number;
  progress_message: string;
  created_at: string;
  completed_at: string | null;
  results: ScanResults | GithubScanResults | null;
  error: string | null;
}

export interface ScanResults {
  type?: 'website';
  url: string;
  scores: ScoreData;
  security: SecurityData;
  tech_stack: TechStackData;
  performance: PerformanceData;
  dns: DNSData;
  mistakes: Mistake[];
  explanations: ExplanationData;
}

export interface GithubScanResults {
  type: 'github';
  url: string;
  repo: string;
  default_branch: string;
  leaked_files: Array<{
    path: string;
    type: string;
    description: string;
    severity: string;
    line?: number | null;
    snippet?: string | null;
  }>;
  score: number;
  roast: string;
}

export interface ScoreData {
  security: { score: number; grade: string };
  performance: { score: number; grade: string };
  seo?: number;
  accessibility?: number;
  overall: { score: number; grade: string };
  mistakes_count: number;
  severity_counts: {
    critical: number;
    high: number;
    medium: number;
    low: number;
  };
}

export interface SecurityData {
  headers: Record<string, {
    present: boolean;
    value: string | null;
    description: string;
    severity: string;
    risk: string;
    warning?: string;
  }>;
  ssl: {
    status: string;
    valid: boolean;
    issuer: string | null;
    expires_at: string | null;
    days_until_expiry: number | null;
    protocol: string | null;
    issues: string[];
  };
  cookies: Array<{
    name: string;
    httponly: boolean;
    secure: boolean;
    samesite: string | null;
    issues: string[];
  }>;
  cors: {
    allow_origin: string | null;
    allow_credentials: boolean;
    issues: string[];
  };
  server_exposure: {
    server_header: string | null;
    x_powered_by: string | null;
    issues: string[];
  };
  error?: string;
}

export interface TechStackData {
  detected: Array<{
    name: string;
    category: string;
    icon: string;
    evidence: string[];
    confidence: string;
  }>;
  categories: Record<string, string[]>;
  meta_generator: string | null;
  language_stack: {
    primary: string;
    all: string[];
  };
  error?: string;
}

export interface PerformanceData {
  ttfb: number | null;
  ttfb_rating: string;
  total_load_time: number | null;
  page_size: number | null;
  page_size_formatted: string | null;
  compression: {
    enabled: boolean;
    type: string;
    brotli: boolean;
    gzip: boolean;
  };
  http_version: string | null;
  caching: {
    cache_control: string;
    has_etag: boolean;
    has_last_modified: boolean;
  };
  resource_hints: {
    preload: number;
    prefetch: number;
    preconnect: number;
    dns_prefetch: number;
  };
  redirect_chain: Array<{ url: string; status: number }>;
  pagespeed?: {
    score: number;
    fcp: string;
    lcp: string;
    cls: string;
    tbt: string;
    si: string;
  } | null;
  error?: string;
}

export interface DNSData {
  hostname: string;
  a_records: string[];
  aaaa_records: string[];
  cname_chain: string[];
  nameservers: string[];
  mx_records: Array<{ priority: number; host: string }>;
  cdn_detected: string | null;
  hosting_provider: string | null;
  dns_provider: string | null;
  email_security: {
    spf: string | null;
    dmarc: string | null;
  };
  ipv6_supported: boolean;
  issues: string[];
  error?: string;
}

export interface Mistake {
  id: string;
  title: string;
  category: 'security' | 'performance' | 'best-practice';
  severity: 'critical' | 'high' | 'medium' | 'low';
  prevalence: number;
  evidence: string;
  what_it_is: string;
  how_it_happens: string;
  risk: string;
  fix: {
    file: string;
    code: string;
  };
  fix_framework: string;
  all_fixes: Record<string, { file: string; code: string }>;
  time_to_fix: string;
}

export interface ExplanationData {
  summary: string;
  priority_actions: Array<{
    title: string;
    why: string;
    time: string;
    severity: string;
  }>;
  estimated_fix_time: string;
  ai_powered: boolean;
}

// ─── API Functions ───

export async function startScan(url: string): Promise<{ scan_id: string }> {
  const res = await fetch(`${API_BASE}/scan`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ url }),
  });

  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    throw new Error(data.detail || 'Failed to start scan');
  }

  return res.json();
}

export async function startGithubScan(url: string): Promise<{ scan_id: string }> {
  const res = await fetch(`${API_BASE}/scan/github`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ url }),
  });

  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    throw new Error(data.detail || 'Failed to start GitHub scan');
  }

  return res.json();
}

export async function getScanStatus(scanId: string): Promise<ScanStatus> {
  const res = await fetch(`${API_BASE}/scan/${scanId}`);

  if (!res.ok) {
    throw new Error('Failed to fetch scan status');
  }

  return res.json();
}

export async function pollScan(
  scanId: string,
  onProgress: (status: ScanStatus) => void,
  intervalMs = 1000,
): Promise<ScanStatus> {
  return new Promise((resolve, reject) => {
    const poll = async () => {
      try {
        const status = await getScanStatus(scanId);
        onProgress(status);

        if (status.status === 'completed') {
          resolve(status);
        } else if (status.status === 'failed') {
          reject(new Error(status.error || 'Scan failed'));
        } else {
          setTimeout(poll, intervalMs);
        }
      } catch (err) {
        reject(err);
      }
    };

    poll();
  });
}

export async function checkHealth(): Promise<boolean> {
  try {
    const res = await fetch(`${API_BASE}/health`);
    return res.ok;
  } catch {
    return false;
  }
}
