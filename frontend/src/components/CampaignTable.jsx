
function CampaignTable({
  campaigns,
  onStatusChange,
  updatingCampaignId
}) {
  return (
    <div className="table-card">

      {/* Table heading and description. */}
      <div className="table-header">
        <div>
          <h2>Campaign Performance</h2>
          <p>Performance breakdown and campaign management</p>
        </div>
      </div>

      {/* Scroll container keeps the table usable on smaller screens. */}
      <div className="table-container">
        <table className="campaign-table">

          {/* Column headings. */}
          <thead>
            <tr>
              <th>Campaign</th>
              <th>Channel</th>
              <th>Status</th>
              <th>Impressions</th>
              <th>Clicks</th>
              <th>Conversions</th>
              <th>CTR</th>
              <th>Conv. Rate</th>
              <th>Conv. Value</th>
              <th>Actions</th>
            </tr>
          </thead>

          {/* Campaign data returned by our backend. */}
          <tbody>
            {campaigns.length === 0 ? (
              <tr>
                <td colSpan="10" className="empty-table">
                  No campaigns found.
                </td>
              </tr>
            ) : (
              campaigns.map((campaign) => {
                // Analytics contains performance metrics in a nested object.
                const metrics = campaign.metrics;

                // Check whether this specific campaign is being updated.
                const isUpdating =
                  updatingCampaignId === campaign.campaign_id;

                // Determine the next status when the button is clicked.
                const nextStatus =
                  campaign.status === "active" ? "paused" : "active";

                return (
                  <tr key={campaign.campaign_id}>
                    <td className="campaign-name">
                      {campaign.campaign_name}
                    </td>

                    <td>
                      <span className="channel-badge">
                        {campaign.channel}
                      </span>
                    </td>

                    <td>
                      <span
                        className={`status-badge ${campaign.status}`}
                      >
                        {campaign.status}
                      </span>
                    </td>

                    <td>{metrics.impressions.toLocaleString()}</td>
                    <td>{metrics.clicks.toLocaleString()}</td>
                    <td>{metrics.conversions.toLocaleString()}</td>
                    <td>{metrics.ctr.toFixed(2)}%</td>
                    <td>{metrics.conversion_rate.toFixed(2)}%</td>
                    <td>${metrics.conversion_value.toFixed(2)}</td>

                    <td>
                      <button
                        className="campaign-action-button"
                        onClick={() =>
                          onStatusChange(
                            campaign.campaign_id,
                            nextStatus
                          )
                        }
                        disabled={isUpdating}
                      >
                        {isUpdating
                          ? "Updating..."
                          : campaign.status === "active"
                            ? "Pause"
                            : "Resume"}
                      </button>
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>

        </table>
      </div>
    </div>
  );
}

export default CampaignTable;
