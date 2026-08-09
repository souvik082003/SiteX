'use client';

interface ProgressBarProps {
  progress: number;
  message: string;
}

const SCAN_STEPS = [
  { label: 'Security Headers', range: [10, 35] },
  { label: 'Tech Stack', range: [35, 50] },
  { label: 'Performance', range: [50, 65] },
  { label: 'DNS Records', range: [65, 75] },
  { label: 'Analyzing', range: [75, 95] },
  { label: 'Finalizing', range: [95, 100] },
];

export default function ProgressBar({ progress, message }: ProgressBarProps) {
  return (
    <div className="progress-container">
      <div className="progress-header">
        <span className="progress-status">{message}</span>
        <span className="progress-percentage">{progress}%</span>
      </div>

      <div className="progress-track">
        <div
          className="progress-fill"
          style={{ width: `${progress}%` }}
        />
      </div>

      <div className="progress-steps">
        {SCAN_STEPS.map((step) => {
          const [start, end] = step.range;
          let status = 'pending';
          if (progress >= end) status = 'completed';
          else if (progress >= start) status = 'active';

          return (
            <div key={step.label} className={`progress-step ${status}`}>
              {status === 'completed' ? '✓' : status === 'active' ? '●' : '○'}
              {step.label}
            </div>
          );
        })}
      </div>
    </div>
  );
}
