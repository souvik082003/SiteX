import React from 'react';
import { GithubScanResults } from '@/lib/api';
import { AlertTriangle, ShieldCheck, Flame, Info, FileCode2 } from 'lucide-react';

interface GithubResultsProps {
  data: GithubScanResults;
}

export default function GithubResults({ data }: GithubResultsProps) {
  // Determine color and icon based on score
  let scoreColor = '#10b981'; // Green
  let Icon = ShieldCheck;
  
  if (data.score <= 30) {
    scoreColor = '#ef4444'; // Red
    Icon = Flame;
  } else if (data.score <= 60) {
    scoreColor = '#f59e0b'; // Orange
    Icon = AlertTriangle;
  } else if (data.score < 100) {
    scoreColor = '#eab308'; // Yellow
    Icon = Info;
  }

  return (
    <div style={{ animation: 'fadeInUp 0.6s ease-out' }}>
      <div style={{
        textAlign: 'center',
        marginBottom: 40,
        padding: '12px 24px',
        borderRadius: 'var(--radius-full)',
        background: 'rgba(139, 92, 246, 0.05)',
        border: '1px solid rgba(139, 92, 246, 0.15)',
        display: 'inline-flex',
        alignItems: 'center',
        gap: 12,
        width: '100%',
        justifyContent: 'center',
      }}>
        <span style={{ color: 'var(--text-muted)' }}>GitHub Repo Scanned:</span>
        <span style={{ color: '#c4b5fd', fontFamily: 'var(--font-mono)', fontSize: 16, fontWeight: 600 }}>
          {data.repo} ({data.default_branch})
        </span>
      </div>

      <div style={{
        background: 'var(--card-bg)',
        border: '1px solid var(--border)',
        borderRadius: 'var(--radius-lg)',
        padding: 40,
        marginBottom: 48,
        textAlign: 'center',
        position: 'relative',
        overflow: 'hidden'
      }}>
        <div style={{ 
          position: 'absolute', 
          top: -20, left: -20, width: 100, height: 100, 
          background: `radial-gradient(circle, ${scoreColor}40 0%, transparent 70%)`,
          filter: 'blur(20px)' 
        }} />
        
        <div style={{ display: 'inline-flex', alignItems: 'center', justifyContent: 'center', width: 80, height: 80, borderRadius: '50%', background: `${scoreColor}15`, marginBottom: 24 }}>
          <Icon size={40} color={scoreColor} />
        </div>
        
        <h2 style={{ fontSize: 24, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 8 }}>
          Security Score: <span style={{ color: scoreColor, fontSize: 32 }}>{data.score}</span> / 100
        </h2>
        
        <p style={{ 
          fontSize: 20, 
          color: 'var(--text-secondary)', 
          maxWidth: 600, 
          margin: '0 auto',
          fontStyle: 'italic',
          lineHeight: 1.5,
          padding: '20px',
          background: 'rgba(0,0,0,0.2)',
          borderRadius: 'var(--radius-md)',
          borderLeft: `4px solid ${scoreColor}`
        }}>
          "{data.roast}"
        </p>
      </div>

      <div className="section-header">
        <div className="section-icon mistakes">
          <FileCode2 size={24} color="#f59e0b" />
        </div>
        <h2 className="section-title">Leaked Files Detected</h2>
        <span className="section-count">
          {data.leaked_files.length} found
        </span>
      </div>

      {data.leaked_files.length === 0 ? (
        <div style={{
          padding: 40,
          textAlign: 'center',
          background: 'var(--card-bg)',
          borderRadius: 'var(--radius-lg)',
          border: '1px dashed var(--border)',
          color: 'var(--text-muted)'
        }}>
          🎉 Incredible! We didn't find any obviously leaked secrets or dangerous files.
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 16, marginBottom: 48 }}>
          {data.leaked_files.map((file, idx) => {
            const isCritical = file.severity === 'critical';
            const isHigh = file.severity === 'high';
            const badgeColor = isCritical ? '#ef4444' : isHigh ? '#f59e0b' : '#3b82f6';
            const badgeBg = isCritical ? 'rgba(239, 68, 68, 0.1)' : isHigh ? 'rgba(245, 158, 11, 0.1)' : 'rgba(59, 130, 246, 0.1)';

            return (
              <div key={idx} style={{
                display: 'flex',
                alignItems: 'flex-start',
                gap: 20,
                background: 'var(--card-bg)',
                border: '1px solid var(--border)',
                borderRadius: 'var(--radius-md)',
                padding: 24,
                position: 'relative',
                overflow: 'hidden'
              }}>
                <div style={{
                  position: 'absolute', left: 0, top: 0, bottom: 0, width: 4,
                  background: badgeColor
                }} />
                
                <div style={{
                  padding: '8px 12px',
                  borderRadius: 'var(--radius-sm)',
                  background: badgeBg,
                  color: badgeColor,
                  fontSize: 12,
                  fontWeight: 600,
                  textTransform: 'uppercase',
                  letterSpacing: '0.05em'
                }}>
                  {file.severity}
                </div>

                <div style={{ flex: 1 }}>
                  <h3 style={{ fontSize: 18, color: 'var(--text-primary)', marginBottom: 8, fontFamily: 'var(--font-mono)' }}>
                    {file.path}
                  </h3>
                  <div style={{ display: 'flex', gap: 12, alignItems: 'center', marginBottom: 8 }}>
                    <span style={{ color: '#c4b5fd', fontWeight: 500 }}>{file.type}</span>
                  </div>
                  <p style={{ color: 'var(--text-secondary)', fontSize: 14, margin: 0 }}>
                    {file.description}
                  </p>
                  
                  {file.snippet && (
                    <div style={{ marginTop: 16 }}>
                      <div style={{ 
                        fontSize: 12, 
                        color: 'var(--text-muted)', 
                        marginBottom: 4,
                        fontFamily: 'var(--font-mono)' 
                      }}>
                        Line {file.line}:
                      </div>
                      <pre style={{
                        background: 'rgba(0,0,0,0.3)',
                        border: '1px solid var(--border)',
                        padding: '12px 16px',
                        borderRadius: 'var(--radius-sm)',
                        overflowX: 'auto',
                        color: '#f87171',
                        fontFamily: 'var(--font-mono)',
                        fontSize: 13,
                        margin: 0,
                        whiteSpace: 'pre-wrap',
                        wordBreak: 'break-all'
                      }}>
                        <code>{file.snippet}</code>
                      </pre>
                    </div>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
