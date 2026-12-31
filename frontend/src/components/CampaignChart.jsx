
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend
} from "recharts";

function CampaignChart({ data }) {
  return (
    <div className="chart-card">
      <div className="chart-header">
        <div>
          <h2>Campaign Performance</h2>
          <p>Impressions and clicks over time</p>
        </div>
      </div>

      {data.length === 0 ? (
        <p>No event data available yet.</p>
      ) : (
        <ResponsiveContainer width="100%" height={320}>
          <AreaChart data={data}>
            <defs>
              <linearGradient id="impressionGradient" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#6366f1" stopOpacity={0.25} />
                <stop offset="95%" stopColor="#6366f1" stopOpacity={0} />
              </linearGradient>
            </defs>

            <CartesianGrid strokeDasharray="3 3" vertical={false} />
            <XAxis dataKey="date" />
            <YAxis />
            <Tooltip />
            <Legend />

            <Area
              type="monotone"
              dataKey="impressions"
              stroke="#6366f1"
              fill="url(#impressionGradient)"
              strokeWidth={2}
            />

            <Area
              type="monotone"
              dataKey="clicks"
              stroke="#10b981"
              fill="transparent"
              strokeWidth={2}
            />
          </AreaChart>
        </ResponsiveContainer>
      )}
    </div>
  );
}

export default CampaignChart;
