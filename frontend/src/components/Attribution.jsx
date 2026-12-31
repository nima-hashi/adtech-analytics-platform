
import { useEffect, useState } from "react";

import {
  MousePointerClick,
  ShoppingCart,
  DollarSign,
  Target
} from "lucide-react";

// Base URL for our FastAPI backend.
const API_URL = "http://127.0.0.1:8000";

function Attribution() {
  // Store the attribution response returned by FastAPI.
  const [attribution, setAttribution] = useState(null);

  // Track loading and error states.
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // Fetch attribution data when this component first loads.
  useEffect(() => {
    async function fetchAttribution() {
      try {
        setLoading(true);
        setError("");

        // Request last-click attribution results from our backend.
        const response = await fetch(`${API_URL}/api/attribution`);

        // Handle unsuccessful API responses.
        if (!response.ok) {
          throw new Error("Failed to fetch attribution data.");
        }

        // Convert the JSON response into a JavaScript object.
        const data = await response.json();

        // Store the response so React can render it.
        setAttribution(data);

      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }

    fetchAttribution();
  }, []);

  // Display a loading message while the API request runs.
  if (loading) {
    return <p>Loading attribution data...</p>;
  }

  // Display an error if the API request fails.
  if (error) {
    return <p className="error-message">{error}</p>;
  }

  // Safely retrieve the conversions array.
  const conversions = attribution?.conversions || [];

  // Calculate how many conversions did not receive attribution.
  const unattributedConversions =
    attribution.total_conversions - attribution.attributed_conversions;

  // Calculate the total conversion value credited to campaigns.
  const attributedValue = conversions
    .filter((conversion) => conversion.attributed_campaign_id !== null)
    .reduce(
      (total, conversion) =>
        total + Number(conversion.conversion_value || 0),
      0
    );

  // Group attributed conversion value by campaign ID.
  const campaignTotals = {};

  conversions.forEach((conversion) => {
    const campaignId = conversion.attributed_campaign_id;

    // Ignore conversions that have no attributed campaign.
    if (campaignId === null) {
      return;
    }

    // Create a campaign entry the first time we encounter it.
    if (!campaignTotals[campaignId]) {
      campaignTotals[campaignId] = {
        campaignId,
        conversions: 0,
        conversionValue: 0
      };
    }

    // Add the conversion and its value to the credited campaign.
    campaignTotals[campaignId].conversions += 1;
    campaignTotals[campaignId].conversionValue +=
      Number(conversion.conversion_value || 0);
  });

  // Convert grouped campaign totals into an array.
  const campaignBreakdown = Object.values(campaignTotals);

  return (
    <section className="attribution-section">

      {/* Page heading */}
      <div className="attribution-heading">
        <div>
          <h2>Conversion Attribution</h2>
          <p>
            Understand which campaigns receive credit for conversions.
          </p>
        </div>

        {/* Show the attribution model returned by the backend. */}
        <span className="attribution-model">
          Last-click attribution
        </span>
      </div>

      {/* Summary metrics */}
      <div className="attribution-metrics">

        <div className="attribution-card">
          <div className="attribution-card-top">
            <span>Total conversions</span>
            <ShoppingCart size={19} />
          </div>

          <h3>{attribution.total_conversions}</h3>
          <p>All recorded conversions</p>
        </div>

        <div className="attribution-card">
          <div className="attribution-card-top">
            <span>Attributed conversions</span>
            <Target size={19} />
          </div>

          <h3>{attribution.attributed_conversions}</h3>
          <p>Conversions credited to a campaign</p>
        </div>

        <div className="attribution-card">
          <div className="attribution-card-top">
            <span>Unattributed conversions</span>
            <MousePointerClick size={19} />
          </div>

          <h3>{unattributedConversions}</h3>
          <p>Conversions without an eligible click</p>
        </div>

        <div className="attribution-card">
          <div className="attribution-card-top">
            <span>Attributed value</span>
            <DollarSign size={19} />
          </div>

          <h3>
            ${attributedValue.toFixed(2)}
          </h3>
          <p>Revenue credited to campaigns</p>
        </div>

      </div>

      {/* Campaign attribution breakdown */}
      <div className="table-card">
        <div className="table-header">
          <div>
            <h2>Campaign Attribution</h2>
            <p>Conversion credit by campaign</p>
          </div>
        </div>

        <div className="table-container">
          <table className="campaign-table">
            <thead>
              <tr>
                <th>Campaign ID</th>
                <th>Conversions</th>
                <th>Attributed value</th>
              </tr>
            </thead>

            <tbody>
              {campaignBreakdown.length === 0 ? (
                <tr>
                  <td colSpan="3" className="empty-table">
                    No attributed conversions found.
                  </td>
                </tr>
              ) : (
                campaignBreakdown.map((campaign) => (
                  <tr key={campaign.campaignId}>
                    <td className="campaign-name">
                      Campaign #{campaign.campaignId}
                    </td>

                    <td>{campaign.conversions}</td>

                    <td>
                      ${campaign.conversionValue.toFixed(2)}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Individual conversion attribution records */}
      <div className="table-card">
        <div className="table-header">
          <div>
            <h2>Conversion Details</h2>
            <p>Individual conversion attribution records</p>
          </div>
        </div>

        <div className="table-container">
          <table className="campaign-table">
            <thead>
              <tr>
                <th>Conversion ID</th>
                <th>User ID</th>
                <th>Conversion campaign</th>
                <th>Attributed campaign</th>
                <th>Click event ID</th>
                <th>Value</th>
              </tr>
            </thead>

            <tbody>
              {conversions.length === 0 ? (
                <tr>
                  <td colSpan="6" className="empty-table">
                    No conversions found.
                  </td>
                </tr>
              ) : (
                conversions.map((conversion) => (
                  <tr key={conversion.conversion_event_id}>
                    <td>{conversion.conversion_event_id}</td>
                    <td>{conversion.user_id || "Unknown"}</td>
                    <td>
                      {conversion.conversion_campaign_id ?? "N/A"}
                    </td>
                    <td>
                      {conversion.attributed_campaign_id ?? "Unattributed"}
                    </td>
                    <td>
                      {conversion.attributed_click_event_id ?? "N/A"}
                    </td>
                    <td>
                      ${Number(conversion.conversion_value).toFixed(2)}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

    </section>
  );
}

export default Attribution;
