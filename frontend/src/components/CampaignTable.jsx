
function CampaignTable({ campaigns }) {
  return (
    <div className="table-card">

      {/* Table heading and description */}
      <div className="table-header">
        <div>
          <h2>Campaign Performance</h2>
          <p>Performance breakdown by campaign</p>
        </div>
      </div>

      {/* Scroll container keeps the table usable on smaller screens */}
      <div className="table-container">
        <table className="campaign-table">

          {/* Column headings */}
          <thead>
            <tr>
              <th>Campaign</th>
              <th>Channel</th>
              <th>Impressions</th>
              <th>Clicks</th>
              <th>Conversions</th>
              <th>CTR</th>
              <th>Conv. Rate</th>
              <th>Conv. Value</th>
            </tr>
          </thead>

          {/* Campaign data returned by our backend */}
          <tbody>
            {campaigns.length === 0 ? (
              <tr>
                <td colSpan="8" className="empty-table">
                  No campaigns found.
                </td>
              </tr>
            ) : (
              campaigns.map((campaign) => {
                // The analytics endpoint returns metrics inside a nested object.
                const metrics = campaign.metrics;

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

                    <td>{metrics.impressions.toLocaleString()}</td>
                    <td>{metrics.clicks.toLocaleString()}</td>
                    <td>{metrics.conversions.toLocaleString()}</td>
                    <td>{metrics.ctr.toFixed(2)}%</td>
                    <td>{metrics.conversion_rate.toFixed(2)}%</td>
                    <td>
                      ${metrics.conversion_value.toFixed(2)}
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
