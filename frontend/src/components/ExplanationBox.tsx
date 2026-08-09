'use client';

import type { ExplanationData } from '@/lib/api';
import { Brain, Clock, Sparkles } from 'lucide-react';

interface ExplanationBoxProps {
  data: ExplanationData;
}

export default function ExplanationBox({ data }: ExplanationBoxProps) {
  return (
    <div>
      <div className="section-header">
        <div className="section-icon" style={{ background: 'rgba(139, 92, 246, 0.15)', border: '1px solid rgba(139, 92, 246, 0.3)' }}>
          <Brain size={24} color="#a78bfa" />
        </div>
        <h2 className="section-title">Analysis Summary</h2>
        {data.ai_powered && (
          <span className="header-badge" style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
            <Sparkles size={16} /> AI Powered
          </span>
        )}
      </div>

      <div className="explanation-box">
        <div className="explanation-summary">{data.summary}</div>

        {data.priority_actions && data.priority_actions.length > 0 && (
          <>
            <div className="mistake-detail-label" style={{ marginBottom: 16 }}>
              Priority Actions
            </div>
            <div className="priority-actions">
              {data.priority_actions.map((action, i) => (
                <div key={i} className="priority-action">
                  <div className="priority-number">{i + 1}</div>
                  <div className="priority-text">
                    <strong>{action.title}</strong>
                  </div>
                  <div className="priority-time" style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                    <Clock size={16} /> {action.time}
                  </div>
                </div>
              ))}
            </div>
          </>
        )}

        <div style={{
          marginTop: 24,
          padding: '16px 20px',
          borderRadius: 'var(--radius-md)',
          background: 'rgba(6, 182, 212, 0.08)',
          border: '1px solid rgba(6, 182, 212, 0.2)',
          display: 'flex',
          alignItems: 'center',
          gap: 16,
        }}>
          <span style={{ color: '#67e8f9', background: 'rgba(6, 182, 212, 0.1)', padding: '10px', borderRadius: '50%' }}>
            <Clock size={24} />
          </span>
          <div>
            <div style={{ fontSize: 14, color: 'var(--text-secondary)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.5px' }}>
              Estimated Total Fix Time
            </div>
            <div style={{ fontSize: 24, fontWeight: 800, fontFamily: 'var(--font-mono)', color: '#67e8f9' }}>
              {data.estimated_fix_time}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
