'use client';

import { useState, useEffect } from 'react';
import type { ScoreData } from '@/lib/api';
import {
  BarChart2, ShieldCheck, Zap, XCircle, AlertTriangle, Info, Lightbulb
} from 'lucide-react';

interface ScoreRingProps {
  score: number;
  grade: string;
  size?: number;
  isMain?: boolean;
}

function ScoreRing({ score, grade, size = 100, isMain = false }: ScoreRingProps) {
  const [animatedScore, setAnimatedScore] = useState(0);
  const radius = (size - 16) / 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (animatedScore / 100) * circumference;

  useEffect(() => {
    const timer = setTimeout(() => setAnimatedScore(score), 300);
    return () => clearTimeout(timer);
  }, [score]);

  return (
    <div className={`score-ring-container`} style={{ width: size, height: size }}>
      <div className="score-ring">
        <svg viewBox={`0 0 ${size} ${size}`}>
          <circle
            className="ring-bg"
            cx={size / 2}
            cy={size / 2}
            r={radius}
          />
          <circle
            className={`ring-fill grade-${grade.toLowerCase()}`}
            cx={size / 2}
            cy={size / 2}
            r={radius}
            strokeDasharray={circumference}
            strokeDashoffset={offset}
          />
        </svg>
        <div className="score-value">
          <span className="score-number" style={isMain ? { fontSize: 64 } : undefined}>
            {animatedScore}
          </span>
          <span className="score-max">/100</span>
        </div>
      </div>
    </div>
  );
}

interface ScoreCardProps {
  scores: ScoreData;
}

export default function ScoreCard({ scores }: ScoreCardProps) {
  return (
    <div className="score-section">
      <div className="score-overview">
        {/* Main Overall Score */}
        <div className="score-card main">
          <div className="score-label">
            <BarChart2 size={24} /> Overall Score
          </div>
          <ScoreRing
            score={scores.overall.score}
            grade={scores.overall.grade}
            size={200}
            isMain={true}
          />
          <div className={`grade-badge grade-${scores.overall.grade.toLowerCase()}`}>
            {scores.overall.grade}
          </div>

          {/* Severity summary */}
          <div className="severity-summary">
            {scores.severity_counts.critical > 0 && (
              <span className="severity-pill critical">
                <XCircle size={18} /> {scores.severity_counts.critical} Critical
              </span>
            )}
            {scores.severity_counts.high > 0 && (
              <span className="severity-pill high">
                <AlertTriangle size={18} /> {scores.severity_counts.high} High
              </span>
            )}
            {scores.severity_counts.medium > 0 && (
              <span className="severity-pill medium">
                <Info size={18} /> {scores.severity_counts.medium} Medium
              </span>
            )}
            {scores.severity_counts.low > 0 && (
              <span className="severity-pill low">
                <Lightbulb size={18} /> {scores.severity_counts.low} Low
              </span>
            )}
          </div>
        </div>

        {/* Security Score */}
        <div className="score-card">
          <div className="score-label">
            <ShieldCheck size={20} /> Security
          </div>
          <ScoreRing
            score={scores.security.score}
            grade={scores.security.grade}
            size={140}
          />
          <div className={`grade-badge grade-${scores.security.grade.toLowerCase()}`}>
            {scores.security.grade}
          </div>
        </div>

        {/* Performance Score */}
        <div className="score-card">
          <div className="score-label">
            <Zap size={20} /> Performance
          </div>
          <ScoreRing
            score={scores.performance.score}
            grade={scores.performance.grade}
            size={140}
          />
          <div className={`grade-badge grade-${scores.performance.grade.toLowerCase()}`}>
            {scores.performance.grade}
          </div>
        </div>
      </div>
    </div>
  );
}
