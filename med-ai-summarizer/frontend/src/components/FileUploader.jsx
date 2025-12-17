import { useState } from "react";
import Loader from "./Loader";
import { uploadFile } from "../../api";

export default function FileUploader({ onExtracted }) {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleUpload = async () => {
    if (!file) return alert("Select a file first!");

    setLoading(true);

    try {
      const data = await uploadFile(file);
      onExtracted(data);
    } catch (err) {
      console.error(err);
      alert("Upload failed.");
    }

    setLoading(false);
  };

  return (
    <div className="bg-white p-6 rounded-xl shadow-md w-full max-w-lg mx-auto">
      <input
        type="file"
        onChange={(e) => setFile(e.target.files[0])}
        className="mb-4 w-full border p-2 rounded"
      />

      <button
        onClick={handleUpload}
        className="bg-blue-600 text-white px-4 py-2 rounded w-full"
      >
        Process Document
      </button>

      {loading && <Loader />}
    </div>
  );
}
