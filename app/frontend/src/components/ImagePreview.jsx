/**
 * ImagePreview
 *
 * Large center panel showing the uploaded inspection image, with an
 * optional overlay of detected corrosion regions drawn dynamically from
 * the `/predict` response (bounding boxes + labels), so nothing about the
 * detections is hardcoded.
 */
export default function ImagePreview({ previewUrl, detections, imageSize }) {
  if (!previewUrl) {
    return (
      <div className="image-preview empty">
        <p className="muted">No image uploaded yet.</p>
      </div>
    );
  }

  return (
    <div className="image-preview">
      <div className="image-wrapper">
        <img src={previewUrl} alt="Uploaded inspection" data-testid="preview-image" />
        {detections && detections.length > 0 && imageSize && (
          <svg
            className="detection-overlay"
            viewBox={`0 0 ${imageSize[0]} ${imageSize[1]}`}
            preserveAspectRatio="none"
            data-testid="detection-overlay"
          >
            {detections.map((det, idx) => {
              const [x1, y1, x2, y2] = det.bbox || [0, 0, 0, 0];
              return (
                <g key={idx}>
                  <rect
                    x={x1}
                    y={y1}
                    width={Math.max(x2 - x1, 0)}
                    height={Math.max(y2 - y1, 0)}
                    className={`bbox bbox-${(det.label || "unknown")}`}
                  />
                  <text x={x1 + 2} y={Math.max(y1 - 4, 10)} className="bbox-label">
                    {(det.label || "unknown").replace(/_/g, " ")} (
                    {((det.confidence ?? 0) * 100).toFixed(0)}%)
                  </text>
                </g>
              );
            })}
          </svg>
        )}
      </div>
    </div>
  );
}
