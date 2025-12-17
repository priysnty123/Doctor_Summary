import { useLocation } from "react-router-dom";
import SummaryCard from "../components/SummaryCard";

export default function SummaryPage() {
  const location = useLocation();
  const summary = location.state?.summary;

  if (!summary)
    return <p className="text-center mt-10">No summary data found.</p>;

  return (
    <div className="p-6 space-y-4">
      <SummaryCard title="Key Findings" content={summary.key_findings} />
      <SummaryCard title="Possible Causes" content={summary.possible_causes} />
      <SummaryCard title="Critical Alerts" content={summary.critical_alerts} />
      <SummaryCard title="Doctor Summary" content={summary.doctor_summary} />
      <SummaryCard title="Patient Summary" content={summary.patient_summary} />
      <SummaryCard
        title="Follow-Up Recommendations"
        content={summary.followup_recommendations}
      />
    </div>
  );
}
