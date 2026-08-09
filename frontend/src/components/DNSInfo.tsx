'use client';

import type { DNSData } from '@/lib/api';
import { Globe, CheckCircle2, XCircle } from 'lucide-react';

interface DNSInfoProps {
  data: DNSData;
}

export default function DNSInfo({ data }: DNSInfoProps) {
  if (data.error) {
    return (
      <div>
        <div className="section-header">
          <div className="section-icon dns">
            <Globe size={24} color="#10b981" />
          </div>
          <h2 className="section-title">DNS & Infrastructure</h2>
        </div>
        <div className="error-box">{data.error}</div>
      </div>
    );
  }

  return (
    <div>
      <div className="section-header">
        <div className="section-icon dns">
          <Globe size={24} color="#10b981" />
        </div>
        <h2 className="section-title">DNS & Infrastructure</h2>
      </div>

      <div className="dns-grid">
        {/* Hostname */}
        <div className="dns-item">
          <div className="dns-item-label">Hostname</div>
          <div className="dns-item-value">{data.hostname}</div>
        </div>

        {/* CDN */}
        <div className="dns-item">
          <div className="dns-item-label">CDN</div>
          <div className={`dns-item-value ${data.cdn_detected ? 'detected' : 'not-found'}`}>
            {data.cdn_detected || 'Not detected'}
          </div>
        </div>

        {/* Hosting */}
        <div className="dns-item">
          <div className="dns-item-label">Hosting / Provider</div>
          <div className={`dns-item-value ${data.hosting_provider ? 'detected' : 'not-found'}`}>
            {data.hosting_provider || 'Unknown'}
          </div>
        </div>

        {/* DNS Provider */}
        <div className="dns-item">
          <div className="dns-item-label">DNS Provider</div>
          <div className={`dns-item-value ${data.dns_provider ? 'detected' : 'not-found'}`}>
            {data.dns_provider || 'Unknown'}
          </div>
        </div>

        {/* A Records */}
        <div className="dns-item">
          <div className="dns-item-label">A Records (IPv4)</div>
          <div className="dns-item-value">
            {data.a_records.length > 0
              ? data.a_records.join(', ')
              : 'None'}
          </div>
        </div>

        {/* IPv6 */}
        <div className="dns-item">
          <div className="dns-item-label">IPv6 Support</div>
          <div className={`dns-item-value ${data.ipv6_supported ? 'detected' : 'not-found'}`} style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
            {data.ipv6_supported
              ? <><CheckCircle2 size={18} /> Yes ({data.aaaa_records[0]}{data.aaaa_records.length > 1 ? ', ...' : ''})</>
              : <><XCircle size={18} /> No AAAA records</>}
          </div>
        </div>

        {/* Nameservers */}
        {data.nameservers.length > 0 && (
          <div className="dns-item">
            <div className="dns-item-label">Nameservers</div>
            <div className="dns-item-value" style={{ fontSize: 14 }}>
              {data.nameservers.slice(0, 4).join('\n')}
            </div>
          </div>
        )}

        {/* Email Security */}
        <div className="dns-item">
          <div className="dns-item-label">Email Security</div>
          <div className="dns-item-value" style={{ fontSize: 15 }}>
            <div style={{ marginBottom: 8, display: 'flex', alignItems: 'center', gap: '8px' }}>
              <span style={{ width: '48px' }}>SPF:</span>
              {data.email_security.spf
                ? <span style={{ color: '#34d399', display: 'flex', alignItems: 'center', gap: '6px' }}><CheckCircle2 size={18} /> Configured</span>
                : <span style={{ color: '#fca5a5', display: 'flex', alignItems: 'center', gap: '6px' }}><XCircle size={18} /> Missing</span>}
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <span style={{ width: '48px' }}>DMARC:</span>
              {data.email_security.dmarc
                ? <span style={{ color: '#34d399', display: 'flex', alignItems: 'center', gap: '6px' }}><CheckCircle2 size={18} /> Configured</span>
                : <span style={{ color: '#fca5a5', display: 'flex', alignItems: 'center', gap: '6px' }}><XCircle size={18} /> Missing</span>}
            </div>
          </div>
        </div>

        {/* CNAME Chain */}
        {data.cname_chain.length > 0 && (
          <div className="dns-item" style={{ gridColumn: '1 / -1' }}>
            <div className="dns-item-label">CNAME Chain</div>
            <div className="dns-item-value" style={{ fontSize: 14 }}>
              {data.cname_chain.join(' → ')}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
