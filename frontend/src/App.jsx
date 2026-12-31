
import { useCallback, useEffect, useState } from "react";

import {
  Eye,
  MousePointerClick,
  ShoppingCart,
  DollarSign
} from "lucide-react";

import Sidebar from "./components/Sidebar";
import Header from "./components/Header";
import MetricCard from "./components/MetricCard";
import CampaignChart from "./components/CampaignChart";
import CampaignTable from "./components/CampaignTable";
import Attribution from "./components/Attribution";
import DataQuality from "./components/DataQuality";
import CreateCampaign from "./components/CreateCampaign";

import "./App.css";

// Base URL for our FastAPI backend.
const API_URL = "http://127.0.0.1:8000";

function App() {
  // Store campaign and event data returned by the backend.
  const [campaigns, setCampaigns] = useState([]);
  const [events, setEvents] = useState([]);

  // Store detailed analytics for each individual campaign.
  const [campaignAnalytics, setCampaignAnalytics] = useState([]);

  // Track loading, errors, and campaign status updates.
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [updatingCampaignId, setUpdatingCampaignId] = useState(null);

  // Fetch campaigns, events, and campaign analytics from FastAPI.
  const fetchDashboardData = useCallback(async () => {
    try {
      setLoading(true);
      setError("");

      // Fetch campaigns and events concurrently.
      const [campaignResponse, eventResponse] = await Promise.all([
        fetch(`${API_URL}/api/campaigns`),
        fetch(`${API_URL}/api/events`)
      ]);

      if (!campaignResponse.ok || !eventResponse.ok) {
        throw new Error("Failed to fetch campaigns or events.");
      }

      const campaignData = await campaignResponse.json();
      const eventData = await eventResponse.json();

      // Fetch analytics for every campaign concurrently.
      const analyticsData = await Promise.all(
        campaignData.map(async (campaign) => {
          const response = await fetch(
            `${API_URL}/api/campaigns/${campaign.id}/analytics`
          );

          if (!response.ok) {
            throw new Error(
              `Failed to fetch analytics for campaign ${campaign.id}.`
            );
          }

          return response.json();
        })
      );

      // Combine performance metrics with campaign management data.
      // Analytics provides campaign_id; the campaign endpoint provides status.
      const combinedCampaignData = analyticsData.map((analytics) => {
        const campaign = campaignData.find(
          (item) => item.id === analytics.campaign_id
        );

        return {
          ...analytics,
          status: campaign?.status ?? "unknown",
          budget: campaign?.budget ?? 0
        };
      });

      // Save the API responses in React state.
      setCampaigns(campaignData);
      setEvents(eventData);
      setCampaignAnalytics(combinedCampaignData);

    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  // Update a campaign's status through the backend API.
  const handleStatusChange = async (campaignId, newStatus) => {
    try {
      setUpdatingCampaignId(campaignId);
      setError("");

      const response = await fetch(
        `${API_URL}/api/campaigns/${campaignId}/status`,
        {
          method: "PUT",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            status: newStatus
          })
        }
      );

      if (!response.ok) {
        throw new Error("Failed to update campaign status.");
      }

      // Refresh campaign information and analytics after the update.
      await fetchDashboardData();

    } catch (err) {
      setError(err.message);
    } finally {
      setUpdatingCampaignId(null);
    }
  };

  // Load dashboard data when the application first mounts.
  useEffect(() => {
    fetchDashboardData();
  }, [fetchDashboardData]);

  // Calculate total impressions.
  const impressions = events.filter(
    (event) => event.event_type === "impression"
  ).length;

  // Calculate total clicks.
  const clicks = events.filter(
    (event) => event.event_type === "click"
  ).length;

  // Calculate total conversions.
  const conversions = events.filter(
    (event) => event.event_type === "conversion"
  ).length;

  // Calculate total conversion value.
  const conversionValue = events
    .filter((event) => event.event_type === "conversion")
    .reduce(
      (total, event) => total + Number(event.conversion_value || 0),
      0
    );

  // Group events by date for the performance chart.
  const eventsByDate = {};

  events.forEach((event) => {
    const date = new Date(event.created_at).toLocaleDateString(
      "en-US",
      { month: "short", day: "numeric" }
    );

    if (!eventsByDate[date]) {
      eventsByDate[date] = {
        date,
        impressions: 0,
        clicks: 0
      };
    }

    if (event.event_type === "impression") {
      eventsByDate[date].impressions += 1;
    }

    if (event.event_type === "click") {
      eventsByDate[date].clicks += 1;
    }
  });

  // Convert grouped data into an array for Recharts.
  const chartData = Object.values(eventsByDate);

  return (
    <div className="dashboard-layout">

      {/* Main sidebar navigation. */}
      <Sidebar />

      <main className="dashboard-main">

        {/* Dashboard title and actions. */}
        <Header />

        <section className="dashboard-content">

          {/* Overview section. */}
          <div id="overview" className="section-heading">
            <div>
              <h2>Performance overview</h2>
              <p>Monitoring {campaigns.length} campaigns.</p>
            </div>
          </div>

          {/* Display loading and error messages. */}
          {loading && <p>Loading dashboard data...</p>}

          {error && (
            <p className="error-message">{error}</p>
          )}

          {/* Render dashboard content after successful API requests. */}
          {!loading && !error && (
            <>
              {/* KPI cards calculated from actual event records. */}
              <div className="metrics-grid">
                <MetricCard
                  title="Impressions"
                  value={impressions.toLocaleString()}
                  change=""
                  description="Total tracked impressions"
                  icon={Eye}
                />

                <MetricCard
                  title="Clicks"
                  value={clicks.toLocaleString()}
                  change=""
                  description="Total tracked clicks"
                  icon={MousePointerClick}
                />

                <MetricCard
                  title="Conversions"
                  value={conversions.toLocaleString()}
                  change=""
                  description="Total tracked conversions"
                  icon={ShoppingCart}
                />

                <MetricCard
                  title="Conversion value"
                  value={`$${conversionValue.toLocaleString("en-US", {
                    minimumFractionDigits: 2,
                    maximumFractionDigits: 2
                  })}`}
                  change=""
                  description="Total tracked conversion value"
                  icon={DollarSign}
                />
              </div>

              {/* Analytics section. */}
              <div id="analytics" className="dashboard-anchor">
                <CampaignChart data={chartData} />
              </div>

              {/* Campaign management and performance section. */}
              <div id="campaigns" className="dashboard-anchor">

                {/* Form for creating new campaigns. */}
                <CreateCampaign
                  onCreated={fetchDashboardData}
                />

                {/* Campaign table includes status and management actions. */}
                <CampaignTable
                  campaigns={campaignAnalytics}
                  onStatusChange={handleStatusChange}
                  updatingCampaignId={updatingCampaignId}
                />
              </div>

              {/* Conversion attribution section. */}
              <div id="attribution" className="dashboard-anchor">
                <Attribution />
              </div>

              {/* Data quality monitoring section. */}
              <div id="data-quality" className="dashboard-anchor">
                <DataQuality />
              </div>
            </>
          )}
        </section>
      </main>
    </div>
  );
}

export default App;
