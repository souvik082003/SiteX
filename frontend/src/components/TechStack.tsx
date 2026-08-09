'use client';

import type { TechStackData } from '@/lib/api';
import { Cpu, Code2, Layers } from 'lucide-react';

interface TechStackProps {
  data: TechStackData;
}

export default function TechStack({ data }: TechStackProps) {
  if (data.error) {
    return (
      <div>
        <div className="section-header">
          <div className="section-icon tech">
            <Cpu size={24} color="#a78bfa" />
          </div>
          <h2 className="section-title">Tech Stack</h2>
        </div>
        <div className="error-box">{data.error}</div>
      </div>
    );
  }

  const detected = data.detected || [];

  return (
    <div>
      <div className="section-header">
        <div className="section-icon tech">
          <Layers size={24} color="#a78bfa" />
        </div>
        <h2 className="section-title">Tech Stack Detected</h2>
        <span className="section-count">{detected.length} technologies</span>
      </div>

      {detected.length === 0 ? (
        <div style={{ padding: '32px', textAlign: 'center', color: 'var(--text-muted)' }}>
          No technologies detected — site may be using uncommon or well-hidden stack
        </div>
      ) : (
        <div className="tech-grid">
          {detected.map((tech, i) => (
            <div key={`${tech.name}-${i}`} className="tech-item">
              <div className="tech-item-icon">
                {/* Fallback to text emoji if no Lucide equivalent, but it's okay for tech stack logos */}
                <span style={{ fontSize: '24px' }}>{tech.icon}</span>
              </div>
              <div className="tech-item-info">
                <div className="tech-item-name">{tech.name}</div>
                <div className="tech-item-category">{tech.category}</div>
              </div>
              <span className={`tech-confidence ${tech.confidence}`}>
                {tech.confidence}
              </span>
            </div>
          ))}

          {/* Language info */}
          {data.language_stack && data.language_stack.primary !== 'Unknown' && (
            <div className="tech-item">
              <div className="tech-item-icon">
                <Code2 size={24} color="#a78bfa" />
              </div>
              <div className="tech-item-info">
                <div className="tech-item-name">{data.language_stack.primary}</div>
                <div className="tech-item-category">Language</div>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
