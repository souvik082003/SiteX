'use client';

import { useState, useCallback } from 'react';
import { startScan, startGithubScan, pollScan, type ScanStatus, type ScanResults, type GithubScanResults } from '@/lib/api';
import ProgressBar from '@/components/ProgressBar';
import ScoreCard from '@/components/ScoreCard';
import TechStack from '@/components/TechStack';
import MistakeCard from '@/components/MistakeCard';
import Performance from '@/components/Performance';
import DNSInfo from '@/components/DNSInfo';
import ExplanationBox from '@/components/ExplanationBox';
import ExportButton from '@/components/ExportButton';
import GithubResults from '@/components/GithubResults';
import {
  Rocket, Search, Shield, Zap, Wrench, FileCode2,
  AlertTriangle, RefreshCw, XCircle
} from 'lucide-react';

type AppState = 'idle' | 'scanning' | 'complete' | 'error';

export default function Home() {
  const [url, setUrl] = useState('');
  const [scanMode, setScanMode] = useState<'website' | 'github'>('website');
  const [state, setState] = useState<AppState>('idle');
  const [progress, setProgress] = useState(0);
  const [progressMessage, setProgressMessage] = useState('');
  const [results, setResults] = useState<ScanResults | GithubScanResults | null>(null);
  const [error, setError] = useState('');
  const [scannedUrl, setScannedUrl] = useState('');

  const handleScan = useCallback(async () => {
    if (!url.trim()) return;

    setState('scanning');
    setProgress(0);
    setProgressMessage('Initializing scan...');
    setError('');
    setResults(null);
    setScannedUrl(url.trim());

    try {
      const { scan_id } = scanMode === 'website' 
        ? await startScan(url.trim())
        : await startGithubScan(url.trim());

      const finalStatus = await pollScan(scan_id, (status: ScanStatus) => {
        setProgress(status.progress);
        setProgressMessage(status.progress_message);
      });

      if (finalStatus.results) {
        setResults(finalStatus.results);
        setState('complete');
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Scan failed');
      setState('error');
    }
  }, [url]);

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && state !== 'scanning') {
      handleScan();
    }
  };

  const handleReset = () => {
    setState('idle');
    setResults(null);
    setError('');
    setProgress(0);
    setUrl('');
  };

  return (
    <>
      <header className="site-header">
        <div className="header-inner">
          <button className="logo" style={{background: 'none', border: 'none', padding: 0, cursor: 'pointer', outline: 'none'}} onClick={(e) => { e.preventDefault(); handleReset(); }}>
            <div className="logo-icon">
              <Search size={22} color="#fff" />
            </div>
            <span className="logo-text">SiteX</span>
          </button>
          <span className="header-badge">BETA</span>
        </div>
      </header>

      <div className="page-container">
        <section className="hero">
          <div className="hero-badge">
            <Rocket size={16} /> Free Website Security & Performance Analyzer
          </div>
          <h1>
            Scan your site —<br />
            <span className="gradient-text">Know every mistake</span>
          </h1>
          <p>
            Paste any URL and get instant security audit, performance metrics,
            tech stack detection — with proof and fix code for every issue found.
          </p>

          <div className="scanner-container">
            <div style={{ display: 'flex', justifyContent: 'center', gap: 16, marginBottom: 24 }}>
              <button 
                onClick={() => setScanMode('website')}
                style={{
                  padding: '8px 24px',
                  borderRadius: 'var(--radius-full)',
                  background: scanMode === 'website' ? 'var(--primary)' : 'rgba(255,255,255,0.05)',
                  color: scanMode === 'website' ? '#000' : 'var(--text-muted)',
                  border: 'none',
                  fontWeight: 600,
                  cursor: 'pointer',
                  transition: 'all 0.2s',
                }}
              >
                Scan Website
              </button>
              <button 
                onClick={() => setScanMode('github')}
                style={{
                  padding: '8px 24px',
                  borderRadius: 'var(--radius-full)',
                  background: scanMode === 'github' ? 'var(--primary)' : 'rgba(255,255,255,0.05)',
                  color: scanMode === 'github' ? '#000' : 'var(--text-muted)',
                  border: 'none',
                  fontWeight: 600,
                  cursor: 'pointer',
                  transition: 'all 0.2s',
                }}
              >
                Scan GitHub Repo
              </button>
            </div>

            <div className="scanner-input-wrapper">
              <div className="scanner-icon">
                <Search size={24} />
              </div>
              <input
                type="url"
                className="scanner-input"
                placeholder={scanMode === 'website' ? "https://example.com" : "https://github.com/owner/repo"}
                value={url}
                onChange={(e) => setUrl(e.target.value)}
                onKeyDown={handleKeyDown}
                disabled={state === 'scanning'}
                id="url-input"
              />
              <button
                className={`scan-button ${state === 'scanning' ? 'scanning' : ''}`}
                onClick={handleScan}
                disabled={state === 'scanning' || !url.trim()}
                id="scan-button"
              >
                {state === 'scanning' ? (
                  <>
                    <RefreshCw size={20} className="animate-spin" style={{ animation: 'spin 1s linear infinite' }} />
                    Scanning...
                  </>
                ) : (
                  <>
                    <Search size={20} /> SCAN
                  </>
                )}
              </button>
            </div>
          </div>

          {state === 'scanning' && (
            <ProgressBar progress={progress} message={progressMessage} />
          )}

          {state === 'error' && (
            <div className="error-box">
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '8px' }}>
                <XCircle size={20} /> {error}
              </div>
              <div style={{ marginTop: 16 }}>
                <button
                  onClick={handleReset}
                  style={{
                    padding: '8px 20px',
                    borderRadius: 'var(--radius-md)',
                    border: '1px solid rgba(239, 68, 68, 0.3)',
                    background: 'transparent',
                    color: '#fca5a5',
                    cursor: 'pointer',
                    fontFamily: 'var(--font-sans)',
                  }}
                >
                  Try Again
                </button>
              </div>
            </div>
          )}
        </section>

        {state === 'complete' && results && (
          <div style={{ animation: 'fadeInUp 0.6s ease-out' }}>
            {results.type === 'github' ? (
              <GithubResults data={results as GithubScanResults} />
            ) : (
              <>
                <div style={{
                  textAlign: 'center',
                  marginBottom: 40,
                  padding: '12px 24px',
                  borderRadius: 'var(--radius-full)',
                  background: 'rgba(6, 182, 212, 0.05)',
                  border: '1px solid rgba(6, 182, 212, 0.15)',
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: 12,
                  width: '100%',
                  justifyContent: 'center',
                }}>
                  <span style={{ color: 'var(--text-muted)' }}>Results for</span>
                  <span style={{ color: '#67e8f9', fontFamily: 'var(--font-mono)', fontSize: 16, fontWeight: 600 }}>
                    {scannedUrl}
                  </span>
                </div>

                <div style={{ display: 'flex', justifyContent: 'flex-end', marginBottom: 24 }}>
                  <ExportButton results={results as ScanResults} url={scannedUrl} />
                </div>

                <ExplanationBox data={(results as ScanResults).explanations} />

                <ScoreCard scores={(results as ScanResults).scores} />

                {(results as ScanResults).mistakes && (results as ScanResults).mistakes.length > 0 && (
                  <div style={{ marginBottom: 64 }}>
                    <div className="section-header">
                      <div className="section-icon mistakes">
                        <AlertTriangle size={24} color="#f59e0b" />
                      </div>
                      <h2 className="section-title">Mistakes Found</h2>
                      <span className="section-count">
                        {(results as ScanResults).mistakes.length} issues
                      </span>
                    </div>
                    <div className="mistakes-list">
                      {(results as ScanResults).mistakes.map((mistake, i) => (
                        <MistakeCard key={mistake.id} mistake={mistake} index={i} />
                      ))}
                    </div>
                  </div>
                )}

                <TechStack data={(results as ScanResults).tech_stack} />

                <Performance data={(results as ScanResults).performance} />

                <DNSInfo data={(results as ScanResults).dns} />
              </>
            )}

            <div style={{
              textAlign: 'center',
              padding: '60px 0',
              marginTop: 40,
            }}>
              <button
                onClick={handleReset}
                className="scan-button"
                style={{ fontSize: 18, padding: '16px 40px', margin: '0 auto' }}
              >
                <Search size={20} /> Scan Another
              </button>
            </div>
          </div>
        )}

        {state === 'idle' && (
          <>
            <div className="stats-bar">
              <div className="stat-item">
                <div className="stat-number">25+</div>
                <div className="stat-label">Security Rules</div>
              </div>
              <div className="stat-item">
                <div className="stat-number">50+</div>
                <div className="stat-label">Tech Signatures</div>
              </div>
              <div className="stat-item">
                <div className="stat-number">4</div>
                <div className="stat-label">Parallel Scanners</div>
              </div>
              <div className="stat-item">
                <div className="stat-number">&lt;30s</div>
                <div className="stat-label">Scan Time</div>
              </div>
            </div>

            <div className="features-grid">
              <div className="feature-card">
                <div className="feature-icon">
                  <Shield size={28} color="#06b6d4" />
                </div>
                <div className="feature-title">Security Audit</div>
                <div className="feature-desc">
                  Checks 12+ security headers, SSL/TLS certificates, cookies, CORS config,
                  and server exposure — with severity ratings.
                </div>
              </div>
              <div className="feature-card">
                <div className="feature-icon">
                  <Zap size={28} color="#ef4444" />
                </div>
                <div className="feature-title">Performance Analysis</div>
                <div className="feature-desc">
                  Measures TTFB, page size, compression, HTTP/2, caching headers,
                  and resource hints — with improvement suggestions.
                </div>
              </div>
              <div className="feature-card">
                <div className="feature-icon">
                  <Wrench size={28} color="#8b5cf6" />
                </div>
                <div className="feature-title">Tech Stack Detection</div>
                <div className="feature-desc">
                  Identifies frameworks, servers, CDNs, CMS, analytics, and programming languages
                  from HTTP headers and HTML analysis.
                </div>
              </div>
              <div className="feature-card">
                <div className="feature-icon">
                  <FileCode2 size={28} color="#10b981" />
                </div>
                <div className="feature-title">Fix Code Included</div>
                <div className="feature-desc">
                  Every mistake comes with framework-specific fix code you can copy-paste,
                  proof of the issue, and estimated time to fix.
                </div>
              </div>
            </div>
          </>
        )}

        <footer className="site-footer">
          <p className="footer-text">
            Built with <span style={{ color: '#ef4444' }}>♥</span> by SiteX — Open source website analyzer
          </p>
        </footer>
      </div>
    </>
  );
}
