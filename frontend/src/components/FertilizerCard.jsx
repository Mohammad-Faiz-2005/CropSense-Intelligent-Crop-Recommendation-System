// 
// CropSense  Fertilizer Card Component
// Displays a single fertilizer quantity (Urea / DAP / MOP)
// 

function FertilizerCard({ label, valueKg, accent = false }) {
  return (
    <div
      className={`rounded-xl p-4 text-center transition-transform hover:-translate-y-0.5 ${
        accent ? "bg-primary-50 shadow-cardHover" : "bg-white shadow-card"
      }`}
    >
      <p className={`text-lg font-bold ${accent ? "text-primary-700" : "text-gray-800"}`}>
        {valueKg} <span className="text-xs font-normal text-gray-400">kg</span>
      </p>
      <p className="text-[11px] text-gray-400 mt-0.5">{label}</p>
    </div>
  );
}

export default FertilizerCard;