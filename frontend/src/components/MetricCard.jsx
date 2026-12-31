
function MetricCard({ title, value, change, description, icon: Icon }) {
  return (
    <div className="metric-card">

      <div className="metric-card-top">
        <span className="metric-title">{title}</span>

        <div className="metric-icon">
          <Icon size={19} />
        </div>
      </div>

      <h2 className="metric-value">{value}</h2>

      <div className="metric-footer">
        <span className="metric-change">{change}</span>
        <span className="metric-description">{description}</span>
      </div>

    </div>
  );
}

export default MetricCard;
