import axios from "axios";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8080";

export const uploadFile = async (file) => {
  const form = new FormData();
  form.append("file", file);

  const res = await axios.post(`${API_BASE}/upload`, form);
  return res.data;
};

export const summarizeText = async (text) => {
  const res = await axios.post(
    `${API_BASE}/summarize`,
    { text },
    {
      headers: { "Content-Type": "application/json" },
    }
  );
  return res.data;
};
