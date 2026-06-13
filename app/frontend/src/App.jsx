import { useEffect, useState } from "react";
import Header from "./components/Header.jsx";
import PlantAssetSelector from "./components/PlantAssetSelector.jsx";
import ImageUploadCard from "./components/ImageUploadCard.jsx";
import ImagePreview from "./components/ImagePreview.jsx";
import AssistantPanel from "./components/AssistantPanel.jsx";
import {
  fetchConfig,
  fetchPlants,
  fetchAssets,
  predictImage,
  sendChatMessage,
} from "./api.js";
import "./index.css";

export default function App() {
  const [appConfig, setAppConfig] = useState(null);

  const [plants, setPlants] = useState([]);
  const [assets, setAssets] = useState([]);
  const [selectedPlant, setSelectedPlant] = useState("");
  const [selectedAsset, setSelectedAsset] = useState("");

  const [previewUrl, setPreviewUrl] = useState(null);
  const [lastResult, setLastResult] = useState(null);

  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);

  // Load dynamic config + plant list on mount
  useEffect(() => {
    fetchConfig()
      .then((cfg) => {
        setAppConfig(cfg);
        setMessages([
          {
            role: "assistant",
            content:
              cfg?.chat?.welcome_message ||
              "Hi! Select a plant and asset, then upload an inspection image.",
          },
        ]);
      })
      .catch(() =>
        setMessages([
          {
            role: "assistant",
            content:
              "Hi! Select a plant and asset, then upload an inspection image.",
          },
        ])
      );

    fetchPlants()
      .then(setPlants)
      .catch(() => setPlants([]));
  }, []);

  // Load assets whenever the selected plant changes
  useEffect(() => {
    if (!selectedPlant) {
      setAssets([]);
      setSelectedAsset("");
      return;
    }

    fetchAssets(selectedPlant)
      .then(setAssets)
      .catch(() => setAssets([]));
    setSelectedAsset("");
  }, [selectedPlant]);

  const handleFileSelect = async (file) => {
    setPreviewUrl(URL.createObjectURL(file));
    setLastResult(null);
    setLoading(true);

    try {
      const result = await predictImage(file, selectedPlant, selectedAsset);
      setLastResult(result);

      const { summary = {}, inspection_report = "" } = result;
      const summaryLine = `Detected ${summary.num_detections ?? 0} region(s) of interest. Overall risk level: ${summary.risk_level ?? "Unknown"}.`;

      setMessages((prev) => [
        ...prev,
        { role: "user", content: `Uploaded image: ${file.name}` },
        { role: "assistant", content: `${summaryLine}\n\n${inspection_report}` },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { role: "user", content: `Uploaded image: ${file.name}` },
        { role: "assistant", content: `Error analyzing image: ${err.message}` },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleSendMessage = async (message) => {
    const newMessages = [...messages, { role: "user", content: message }];
    setMessages(newMessages);
    setLoading(true);

    try {
      const history = newMessages
        .filter((m) => m.role === "user" || m.role === "assistant")
        .slice(0, -1)
        .map((m) => ({ role: m.role, content: m.content }));

      const { reply } = await sendChatMessage(message, selectedPlant, selectedAsset, history);
      setMessages((prev) => [...prev, { role: "assistant", content: reply }]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: `Error: ${err.message}` },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const imageSize =
    appConfig?.vision_model?.image_size != null
      ? Array.isArray(appConfig.vision_model.image_size)
        ? appConfig.vision_model.image_size
        : [appConfig.vision_model.image_size, appConfig.vision_model.image_size]
      : null;

  return (
    <div className="app-shell">
      <Header title={appConfig?.project?.name ? "Corrosion Detector and Assistant" : undefined} />

      <div className="app-body">
        <aside className="sidebar">
          <PlantAssetSelector
            plants={plants}
            assets={assets}
            selectedPlant={selectedPlant}
            selectedAsset={selectedAsset}
            onPlantChange={setSelectedPlant}
            onAssetChange={setSelectedAsset}
          />
          <ImageUploadCard onFileSelect={handleFileSelect} />
        </aside>

        <main className="main-panel">
          <ImagePreview
            previewUrl={previewUrl}
            detections={lastResult?.detections}
            imageSize={imageSize}
          />
        </main>

        <section className="assistant-section">
          <AssistantPanel
            title="Assistant"
            messages={messages}
            onSend={handleSendMessage}
            loading={loading}
          />
        </section>
      </div>
    </div>
  );
}
