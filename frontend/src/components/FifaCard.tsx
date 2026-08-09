'use client';

import React from 'react';

interface FifaCardProps {
  score: number;
  domain: string;
  stats: {
    sec: number;
    prf: number;
    seo: number;
    a11y: number;
  };
}

export default function FifaCard({ score, domain, stats }: FifaCardProps) {
  // Determine card tier based on score
  let cardClass = 'bronze';
  if (score >= 90) cardClass = 'gold';
  else if (score >= 70) cardClass = 'silver';

  // Get domain for favicon
  const faviconUrl = `https://www.google.com/s2/favicons?domain=${domain}&sz=128`;

  // Format domain to be short (remove https://www, keep only domain.com)
  const shortDomain = domain.replace(/^(?:https?:\/\/)?(?:www\.)?/i, '').split('/')[0];

  return (
    <div className={`fifa-card ${cardClass}`} id="fifa-card-capture">
      <div className="fifa-card-inner">
        {/* Holographic overlay */}
        <div className="fifa-holo-overlay"></div>

        {/* Top Section */}
        <div className="fifa-top-row">
          <div className="fifa-rating-section">
            <div className="fifa-overall">{score}</div>
            <div className="fifa-position">WEB</div>
            <img src={faviconUrl} alt="Favicon" className="fifa-flag" crossOrigin="anonymous" />
          </div>
          <div className="fifa-player-img-placeholder">
            {/* We could put a generic cool icon here, but keeping it clean works too */}
          </div>
        </div>

        {/* Name Section */}
        <div className="fifa-name">{shortDomain.toUpperCase()}</div>

        <div className="fifa-divider"></div>

        {/* Stats Grid */}
        <div className="fifa-stats-grid">
          <div className="fifa-stat-col">
            <div className="fifa-stat">
              <span className="fifa-stat-val">{stats.sec}</span>
              <span className="fifa-stat-lbl">SEC</span>
            </div>
            <div className="fifa-stat">
              <span className="fifa-stat-val">{stats.prf}</span>
              <span className="fifa-stat-lbl">PRF</span>
            </div>
          </div>
          <div className="fifa-stat-col">
            <div className="fifa-stat">
              <span className="fifa-stat-val">{stats.seo}</span>
              <span className="fifa-stat-lbl">SEO</span>
            </div>
            <div className="fifa-stat">
              <span className="fifa-stat-val">{stats.a11y}</span>
              <span className="fifa-stat-lbl">A11Y</span>
            </div>
          </div>
        </div>

        <div className="fifa-divider"></div>

        {/* Footer */}
        <div className="fifa-footer">
          SITEX
        </div>
      </div>
    </div>
  );
}
