'use client';

import type { PerformanceData } from '@/lib/api';
import { Zap, CheckCircle2, AlertCircle, XCircle } from 'lucide-react';

interface PerformanceProps {
  data: PerformanceData;
}

export default function Performance({ data }: PerformanceProps) {
  if (data.error) {
    return (
      <div>
        <div className="section-header">
          <div className="section-icon performance">
            <Zap size={24} color="#06b6d4" />
          </div>
          <h2 className="section-title">Performance</h2>
        </div>
        <div className="error-box">{data.error}</div>
      </div>
    );
  }

  const ttfbClass = data.ttfb_rating === 'excellent' || data.ttfb_rating === 'good'
    ? 'good' : data.ttfb_rating === 'needs_improvement' ? 'ok' : 'bad';

  const sizeClass = (data.page_size || 0) < 1_500_000
    ? 'good' : (data.page_size || 0) < 3_000_000 ? 'ok' : 'bad';

  return (
    <div>
      <div className="section-header">
        <div className="section-icon performance">
          <Zap size={24} color="#06b6d4" />
        </div>
        <h2 className="section-title">Performance Metrics</h2>
      </div>

      <div className="perf-grid">
        {/* TTFB */}
        <div className="perf-metric">
          <div className="perf-metric-label">Time to First Byte</div>
          <div className={`perf-metric-value ${ttfbClass}`}>
            {data.ttfb ? `${Math.round(data.ttfb)}ms` : 'N/A'}
          </div>
          <div className="perf-metric-hint" style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
            {data.ttfb_rating === 'excellent' ? <><CheckCircle2 size={16} color="#10b981" /> Excellent</> :
              data.ttfb_rating === 'good' ? <><CheckCircle2 size={16} color="#10b981" /> Good</> :
                data.ttfb_rating === 'needs_improvement' ? <><AlertCircle size={16} color="#f59e0b" /> Needs work</> :
                  <><XCircle size={16} color="#ef4444" /> Slow</>}
          </div>
        </div>

        {/* Page Size */}
        <div className="perf-metric">
          <div className="perf-metric-label">Page Size</div>
          <div className={`perf-metric-value ${sizeClass}`}>
            {data.page_size_formatted || 'N/A'}
          </div>
          <div className="perf-metric-hint" style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
            {(data.page_size || 0) < 1_500_000 ? <><CheckCircle2 size={16} color="#10b981" /> Optimal</> :
              (data.page_size || 0) < 3_000_000 ? <><AlertCircle size={16} color="#f59e0b" /> Could be smaller</> :
                <><XCircle size={16} color="#ef4444" /> Too large</>}
          </div>
        </div>

        {/* Compression */}
        <div className="perf-metric">
          <div className="perf-metric-label">Compression</div>
          <div className={`perf-metric-value ${data.compression.enabled ? 'good' : 'bad'}`}>
            {data.compression.brotli ? 'Brotli' :
              data.compression.gzip ? 'Gzip' : 'None'}
          </div>
          <div className="perf-metric-hint" style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
            {data.compression.brotli ? <><CheckCircle2 size={16} color="#10b981" /> Best compression</> :
              data.compression.gzip ? <><AlertCircle size={16} color="#f59e0b" /> Good, try Brotli</> :
                <><XCircle size={16} color="#ef4444" /> Not compressed</>}
          </div>
        </div>

        {/* HTTP Version */}
        <div className="perf-metric">
          <div className="perf-metric-label">HTTP Version</div>
          <div className={`perf-metric-value ${data.http_version?.includes('2') || data.http_version?.includes('3') ? 'good' : 'ok'
            }`}>
            {data.http_version || 'Unknown'}
          </div>
          <div className="perf-metric-hint" style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
            {data.http_version?.includes('2') ? <><CheckCircle2 size={16} color="#10b981" /> Multiplexed</> :
              data.http_version?.includes('3') ? <><CheckCircle2 size={16} color="#10b981" /> QUIC enabled</> :
                <><AlertCircle size={16} color="#f59e0b" /> Consider HTTP/2</>}
          </div>
        </div>

        {/* Caching */}
        <div className="perf-metric">
          <div className="perf-metric-label">Cache Control</div>
          <div className={`perf-metric-value ${data.caching.cache_control !== 'Not set' ? 'good' : 'bad'
            }`} style={{ fontSize: 24, display: 'flex', alignItems: 'center', gap: '8px' }}>
            {data.caching.cache_control !== 'Not set'
              ? <><CheckCircle2 size={28} /> Configured</>
              : <><XCircle size={28} /> Missing</>}
          </div>
          <div className="perf-metric-hint">
            {data.caching.has_etag ? 'ETag present' : 'No ETag'}
            {data.caching.has_last_modified ? ' • Last-Modified ✓' : ''}
          </div>
        </div>

        {/* Redirects */}
        <div className="perf-metric">
          <div className="perf-metric-label">Redirects</div>
          <div className={`perf-metric-value ${data.redirect_chain.length === 0 ? 'good' :
              data.redirect_chain.length <= 2 ? 'ok' : 'bad'
            }`}>
            {data.redirect_chain.length}
          </div>
          <div className="perf-metric-hint" style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
            {data.redirect_chain.length === 0 ? <><CheckCircle2 size={16} color="#10b981" /> No redirects</> :
              data.redirect_chain.length <= 2 ? <><AlertCircle size={16} color="#f59e0b" /> Acceptable</> :
                <><XCircle size={16} color="#ef4444" /> Too many</>}
          </div>
        </div>
      </div>

      {/* Core Web Vitals */}
      {data.pagespeed && (
        <div style={{ marginBottom: 48 }}>
          <div className="section-header" style={{ marginTop: 40, marginBottom: 24 }}>
            <div className="section-icon performance">
              <Zap size={24} color="#06b6d4" />
            </div>
            <h2 className="section-title">Core Web Vitals (Lighthouse)</h2>
          </div>
          <div className="perf-grid">
            <div className="perf-metric">
              <div className="perf-metric-label">Performance Score</div>
              <div className={`perf-metric-value ${data.pagespeed.score >= 90 ? 'good' : data.pagespeed.score >= 50 ? 'ok' : 'bad'}`}>
                {data.pagespeed.score} / 100
              </div>
              <div className="perf-metric-hint">Official Lighthouse Score</div>
            </div>
            <div className="perf-metric">
              <div className="perf-metric-label">Largest Contentful Paint (LCP)</div>
              <div className="perf-metric-value ok" style={{ color: 'var(--text-primary)' }}>
                {data.pagespeed.lcp}
              </div>
              <div className="perf-metric-hint">Loading performance</div>
            </div>
            <div className="perf-metric">
              <div className="perf-metric-label">Cumulative Layout Shift (CLS)</div>
              <div className="perf-metric-value ok" style={{ color: 'var(--text-primary)' }}>
                {data.pagespeed.cls}
              </div>
              <div className="perf-metric-hint">Visual stability</div>
            </div>
            <div className="perf-metric">
              <div className="perf-metric-label">Total Blocking Time (TBT)</div>
              <div className="perf-metric-value ok" style={{ color: 'var(--text-primary)' }}>
                {data.pagespeed.tbt}
              </div>
              <div className="perf-metric-hint">Interactivity</div>
            </div>
          </div>
        </div>
      )}

      {/* Resource Hints */}
      {data.resource_hints && (
        <div style={{ marginBottom: 64 }}>
          <div className="mistake-detail-label" style={{ marginBottom: 16 }}>Resource Hints Found</div>
          <div style={{ display: 'flex', gap: 16, flexWrap: 'wrap' }}>
            <span className={`severity-pill ${data.resource_hints.preload > 0 ? 'low' : 'medium'}`}>
              Preload: {data.resource_hints.preload}
            </span>
            <span className={`severity-pill ${data.resource_hints.prefetch > 0 ? 'low' : 'medium'}`}>
              Prefetch: {data.resource_hints.prefetch}
            </span>
            <span className={`severity-pill ${data.resource_hints.preconnect > 0 ? 'low' : 'medium'}`}>
              Preconnect: {data.resource_hints.preconnect}
            </span>
            <span className={`severity-pill ${data.resource_hints.dns_prefetch > 0 ? 'low' : 'medium'}`}>
              DNS Prefetch: {data.resource_hints.dns_prefetch}
            </span>
          </div>
        </div>
      )}
    </div>
  );
}
