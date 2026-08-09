'use client';

import { useState, useRef } from 'react';
import type { ScanResults } from '@/lib/api';
import { Download, Share2, X } from 'lucide-react';
import { toPng } from 'html-to-image';
import FifaCard from './FifaCard';

interface ExportButtonProps {
  results: ScanResults;
  url: string;
}

export default function ExportButton({ results, url }: ExportButtonProps) {
  const [showModal, setShowModal] = useState(false);
  const [isExporting, setIsExporting] = useState(false);
  const cardRef = useRef<HTMLDivElement>(null);

  const handleDownloadImage = async () => {
    if (!cardRef.current) return;

    try {
      setIsExporting(true);
      // Generate PNG
      const dataUrl = await toPng(cardRef.current, {
        quality: 1.0,
        pixelRatio: 3, // High-res for sharing
        backgroundColor: 'transparent'
      });

      // Trigger download
      const link = document.createElement('a');
      link.download = `sitex-score-${url.replace(/[^a-z0-9]/gi, '_').toLowerCase()}.png`;
      link.href = dataUrl;
      link.click();

    } catch (err) {
      console.error('Failed to export card', err);
    } finally {
      setIsExporting(false);
    }
  };

  return (
    <>
      <button
        onClick={() => setShowModal(true)}
        className="scan-button"
        style={{
          background: 'linear-gradient(135deg, #f59e0b, #d97706)',
          border: 'none',
          padding: '12px 24px',
          color: '#fff',
          fontSize: '15px',
          boxShadow: '0 4px 14px rgba(245, 158, 11, 0.4)'
        }}
      >
        <Share2 size={18} />
        Generate Flex Card
      </button>

      {showModal && (
        <div className="fifa-export-modal" onClick={() => setShowModal(false)}>
          <button
            className="mac-copy"
            style={{ position: 'absolute', top: 32, right: 32, padding: 12, background: 'rgba(255,255,255,0.1)' }}
            onClick={() => setShowModal(false)}
          >
            <X size={24} color="#fff" />
          </button>

          <div onClick={(e) => e.stopPropagation()}>
            <div ref={cardRef}>
              <FifaCard
                score={results.scores.overall.score}
                domain={url}
                stats={{
                  sec: results.scores.security.score,
                  prf: results.scores.performance.score,
                  seo: results.scores.seo || 0, // Fallback if missing
                  a11y: results.scores.accessibility || 0
                }}
              />
            </div>

            <div className="fifa-export-actions">
              <button
                onClick={handleDownloadImage}
                disabled={isExporting}
                className="scan-button"
                style={{
                  background: '#10b981',
                  border: 'none',
                  padding: '12px 24px',
                  color: '#fff',
                  width: '100%',
                  justifyContent: 'center',
                  opacity: isExporting ? 0.7 : 1
                }}
              >
                <Download size={18} />
                {isExporting ? 'Generating...' : 'Download Image'}
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
