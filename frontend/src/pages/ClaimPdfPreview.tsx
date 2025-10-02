import React, { useState, useEffect } from "react";

interface ClaimPdfPreviewProps {
  claimNumber?: string | null;
  previewKey: number;
  apiBaseUrl: string;
}

const ClaimPdfPreview: React.FC<ClaimPdfPreviewProps> = ({
  claimNumber,
  previewKey,
  apiBaseUrl,
}) => {
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!claimNumber) {
      setError("Claim number not provided");
      return;
    }
    setError(null);
  }, [claimNumber]);

  if (error) {
    return <p className="text-red-500">{error}</p>;
  }

  if (!claimNumber) {
    return <p>Loading PDF preview...</p>;
  }

  const previewUrl = `${apiBaseUrl}/pdf/claim/${claimNumber}/report`;

  return (
    <iframe
      src={previewUrl}
      key={previewKey}
      title={`Claim PDF Preview for claim ${claimNumber}`}
      aria-label={`PDF Preview for claim ${claimNumber}`}
      width="100%"
      height="600px"
      className="border rounded"
      style={{ minHeight: '600px' }}
    />
  );
};

export default ClaimPdfPreview;
