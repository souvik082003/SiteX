'use client';

import type { ScanResults } from '@/lib/api';
import { Download, FileText } from 'lucide-react';

interface ExportButtonProps {
  results: ScanResults;
  url: string;
}

export default function ExportButton({ results, url }: ExportButtonProps) {
  
  const handleExportPDF = () => {
    window.print();
  };

  const handleExportJSON = () => {
    const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(results, null, 2));
    const downloadAnchorNode = document.createElement('a');
    downloadAnchorNode.setAttribute("href", dataStr);
    downloadAnchorNode.setAttribute("download", `sitex-report-${url.replace(/[^a-z0-9]/gi, '_').toLowerCase()}.json`);
    document.body.appendChild(downloadAnchorNode); // required for firefox
    downloadAnchorNode.click();
    downloadAnchorNode.remove();
  };

  return (
    <div style={{ display: 'flex', gap: '12px' }}>
      <button
        onClick={handleExportJSON}
        className="scan-button"
        style={{
          background: 'rgba(56, 189, 248, 0.1)',
          border: '1px solid rgba(56, 189, 248, 0.3)',
          padding: '10px 20px',
          color: '#38bdf8',
          fontSize: '15px',
          margin: 0
        }}
      >
        <Download size={18} />
        Export JSON
      </button>

      <button
        onClick={handleExportPDF}
        className="scan-button"
        style={{
          background: 'linear-gradient(135deg, #10b981, #059669)',
          border: 'none',
          padding: '10px 20px',
          color: '#fff',
          fontSize: '15px',
          boxShadow: '0 4px 14px rgba(16, 185, 129, 0.4)',
          margin: 0
        }}
      >
        <FileText size={18} />
        Export PDF
      </button>
    </div>
  );
}
