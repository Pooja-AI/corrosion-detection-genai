import { useRef } from "react";

/**
 * ImageUploadCard
 *
 * "Upload the Image" / "Browse here" control from the design. Selecting a
 * file previews it in the center panel and (if a plant + asset are
 * selected) automatically triggers analysis via the parent's onFileSelect.
 */
export default function ImageUploadCard({ onFileSelect, disabled }) {
  const inputRef = useRef(null);

  const handleChange = (event) => {
    const file = event.target.files?.[0];
    if (file) {
      onFileSelect(file);
    }
  };

  const handleBrowseClick = () => {
    inputRef.current?.click();
  };

  return (
    <div className="upload-card">
      <div className="upload-icon" aria-hidden="true">
        ⬆
      </div>
      <p className="upload-label">Upload the Image</p>

      <input
        ref={inputRef}
        type="file"
        accept="image/jpeg,image/png,image/bmp"
        onChange={handleChange}
        data-testid="file-input"
        style={{ display: "none" }}
        disabled={disabled}
      />

      <button
        type="button"
        className="browse-button"
        onClick={handleBrowseClick}
        disabled={disabled}
        data-testid="browse-button"
      >
        Browse here
      </button>

      {disabled && (
        <p className="upload-hint">Select a plant and asset first.</p>
      )}
    </div>
  );
}
