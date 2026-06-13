/**
 * PlantAssetSelector
 *
 * Renders the "Select Plant ID" and "Select Asset ID" dropdowns. Options
 * are fetched dynamically from the backend (`/plants` and
 * `/plants/{id}/assets`) - nothing is hardcoded here.
 */
export default function PlantAssetSelector({
  plants,
  assets,
  selectedPlant,
  selectedAsset,
  onPlantChange,
  onAssetChange,
}) {
  return (
    <div className="selector-group">
      <div className="field">
        <label htmlFor="plant-select">Select Plant ID:</label>
        <select
          id="plant-select"
          data-testid="plant-select"
          value={selectedPlant}
          onChange={(e) => onPlantChange(e.target.value)}
        >
          <option value="">Select Plant ID</option>
          {plants.map((plant) => (
            <option key={plant.id} value={plant.id}>
              {plant.name} ({plant.id})
            </option>
          ))}
        </select>
      </div>

      <div className="field">
        <label htmlFor="asset-select">Select Asset ID:</label>
        <select
          id="asset-select"
          data-testid="asset-select"
          value={selectedAsset}
          onChange={(e) => onAssetChange(e.target.value)}
          disabled={!selectedPlant}
        >
          <option value="">Select Asset ID</option>
          {assets.map((asset) => (
            <option key={asset.id} value={asset.id}>
              {asset.name} ({asset.id})
            </option>
          ))}
        </select>
      </div>
    </div>
  );
}
