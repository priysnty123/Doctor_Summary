import { useState } from "react";
import { useNavigate } from "react-router-dom";
import FileUploader from "../components/FileUploader";
import { summarizeText } from "../../api";
import Loader from "../components/Loader";

export default function UploadPage() {
  const [ocrData, setOcrData] = useState(null);
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleOCRDone = async (data) => {
    setOcrData(data);

    setLoading(true);
    const result = await summarizeText(data.text);
    setSummary(result);
    navigate("/summary", { state: { summary: result } });
    setLoading(false);
  };

  return (
    <div className="p-6">

      <FileUploader onExtracted={handleOCRDone} />

      {loading && <Loader />}

      {summary && !loading && (
        <div className="mt-6 bg-gray-100 p-4 rounded-lg">
          <div className="text-green-700 font-semibold">Summary ready.</div>
        </div>
      )}
    </div>
  );
}
