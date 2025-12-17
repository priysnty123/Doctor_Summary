export default function SummaryCard({ title, content }) {
  if (!content) return null;

  const isList = Array.isArray(content);

  return (
    <div className="bg-white p-4 rounded-lg shadow">
      <h2 className="text-lg font-bold mb-2">{title}</h2>

      {isList ? (
        <ul className="list-disc ml-6 space-y-1">
          {content.map((item, idx) => (
            <li key={idx}>{item}</li>
          ))}
        </ul>
      ) : (
        <p className="whitespace-pre-line">{content}</p>
      )}
    </div>
  );
}
