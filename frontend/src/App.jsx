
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

  // Track loading and error states.
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // Fetch campaigns, events, and campaign analytics from FastAPI.
  // useCallback allows this function to be reused after creating a campaign.
  const fetchDashboardData = useCallback(async () => {
    try {
      setLoading(true);
      setError("");

      // Fetch campaigns and events concurrently.
      const [campaignResponse, eventResponse] = await Promise.all([
        fetch(`${API_URL}/api/campaigns`),
        fetch(`${API_URL}/api/events`)
      ]);

      // Stop if either request failed.
      if (!campaignResponse.ok || !eventResponse.ok) {
        throw new Error("Failed to fetch campaigns or events.");
      }

      // Convert API responses into JavaScript arrays.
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

      // Save all API responses in React state.
      setCampaigns(campaignData);
      setEvents(eventData);
      setCampaignAnalytics(analyticsData);

    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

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
    // Format the event timestamp as a readable date.
    const date = new Date(event.created_at).toLocaleDateString(
      "en-US",
      { month: "short", day: "numeric" }
    );

    // Initialize a date if it doesn't exist.
    if (!eventsByDate[date]) {
      eventsByDate[date] = {
        date,
        impressions: 0,
        clicks: 0
      };
    }

    // Count impressions and clicks.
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
                  onCreated={() => fetchDashboardData()}
                />

                {/* Performance table refreshes after campaign creation. */}
                <CampaignTable campaigns={campaignAnalytics} />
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
