'use client';

import { useState } from 'react';
import type { Mistake } from '@/lib/api';
import { 
  XCircle, AlertTriangle, Info, Lightbulb, Activity, Clock, 
  ChevronDown, Copy, Check, Info as InfoIcon, Zap, Code2
} from 'lucide-react';

interface MistakeCardProps {
  mistake: Mistake;
  index: number;
}

export default function MistakeCard({ mistake, index }: MistakeCardProps) {
  const [expanded, setExpanded] = useState(index < 2); // Expand first 2
  const [copied, setCopied] = useState(false);
  const [activeTab, setActiveTab] = useState<'overview' | 'how' | 'fix'>('overview');

  const handleCopy = async (code: string) => {
    try {
      await navigator.clipboard.writeText(code);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      // Fallback
    }
  };

  const SeverityIcon = {
    critical: XCircle,
    high: AlertTriangle,
    medium: Info,
    low: Lightbulb,
  }[mistake.severity];

  return (
    <div className={`mistake-card ${expanded ? 'expanded' : ''} severity-${mistake.severity}`}>
      {/* Header section (always visible) */}
      <div
        className="mistake-card-header"
        onClick={() => setExpanded(!expanded)}
      >
        <div className={`mistake-severity-bar ${mistake.severity}`} />

        <div className="mistake-header-content">
          <div className="mistake-title-row">
            <span className={`mistake-severity-badge ${mistake.severity}`}>
              <SeverityIcon size={16} /> {mistake.severity}
            </span>
            <span className="mistake-title">{mistake.title}</span>
          </div>
          {/* Only show brief evidence if not expanded, or if expanded show it inside */}
          {!expanded && (
            <div className="mistake-evidence-preview">
              {mistake.evidence.substring(0, 80)}{mistake.evidence.length > 80 ? '...' : ''}
            </div>
          )}
        </div>

        <div className="mistake-header-actions">
          <span className="mistake-prevalence-badge" title={`${mistake.prevalence}% of sites have this issue`}>
            <Activity size={14} /> {mistake.prevalence}%
          </span>
          <span className="mistake-expand">
            <ChevronDown size={24} />
          </span>
        </div>
      </div>

      {/* Expanded Content */}
      <div className="mistake-details">
        {/* Navigation Tabs */}
        <div className="mistake-tabs">
          <button 
            className={`mistake-tab ${activeTab === 'overview' ? 'active' : ''}`}
            onClick={() => setActiveTab('overview')}
          >
            <InfoIcon size={16} /> Overview
          </button>
          <button 
            className={`mistake-tab ${activeTab === 'how' ? 'active' : ''}`}
            onClick={() => setActiveTab('how')}
          >
            <Zap size={16} /> How it happens
          </button>
          <button 
            className={`mistake-tab ${activeTab === 'fix' ? 'active' : ''}`}
            onClick={() => setActiveTab('fix')}
          >
            <Code2 size={16} /> Fix it
          </button>
        </div>

        <div className="mistake-tab-content">
          {/* OVERVIEW TAB */}
          {activeTab === 'overview' && (
            <div className="tab-pane">
              <div className="mistake-detail-section">
                <div className="mistake-detail-label">Proof / Evidence</div>
                <div className="mistake-evidence-box">
                  <div className="evidence-dot"></div>
                  {mistake.evidence}
                </div>
              </div>

              <div className="mistake-detail-section">
                <div className="mistake-detail-label">What is this?</div>
                <div className="mistake-text-content">{mistake.what_it_is}</div>
              </div>

              <div className="mistake-detail-section">
                <div className="mistake-detail-label risk-label">Why it matters</div>
                <div className="mistake-risk-box">
                  <AlertTriangle size={18} className="risk-icon" />
                  <span>{mistake.risk}</span>
                </div>
              </div>
            </div>
          )}

          {/* HOW IT HAPPENS TAB */}
          {activeTab === 'how' && (
            <div className="tab-pane">
              <div className="mistake-detail-section">
                <div className="mistake-detail-label">How developers make this mistake</div>
                <div className="mistake-text-content" style={{ fontSize: '15px', lineHeight: '1.6' }}>
                  {mistake.how_it_happens}
                </div>
              </div>
            </div>
          )}

          {/* FIX IT TAB */}
          {activeTab === 'fix' && (
            <div className="tab-pane">
              {mistake.fix && mistake.fix.code ? (
                <div className="mistake-detail-section">
                  <div className="mistake-fix-header">
                    <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                      <span className="mistake-detail-label" style={{ margin: 0 }}>Solution for</span>
                      <span className="mistake-fix-framework">{mistake.fix_framework}</span>
                    </div>
                    <span className="mistake-fix-time">
                      <Clock size={16} /> Est. {mistake.time_to_fix}
                    </span>
                  </div>

                  <div className="mac-window">
                    <div className="mac-header">
                      <div className="mac-buttons">
                        <span className="mac-btn close"></span>
                        <span className="mac-btn min"></span>
                        <span className="mac-btn max"></span>
                      </div>
                      <span className="mac-filename">{mistake.fix.file}</span>
                      <button
                        className="mac-copy"
                        onClick={(e) => {
                          e.stopPropagation();
                          handleCopy(mistake.fix.code);
                        }}
                      >
                        {copied ? <Check size={16} color="#10b981" /> : <Copy size={16} />}
                      </button>
                    </div>
                    <pre className="mac-code"><code>{mistake.fix.code}</code></pre>
                  </div>

                  {Object.keys(mistake.all_fixes).length > 1 && (
                    <div className="alternative-fixes">
                      <div className="alt-fix-label">Also available for:</div>
                      <div className="alt-fix-tags">
                        {Object.keys(mistake.all_fixes)
                          .filter(k => k !== mistake.fix_framework)
                          .map(framework => (
                            <span key={framework} className="alt-fix-tag">
                              {framework}
                            </span>
                          ))
                        }
                      </div>
                    </div>
                  )}
                </div>
              ) : (
                <div className="mistake-text-content">No specific code fix available. Please review documentation.</div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
