
import { useState } from "react";

const API_URL = "http://127.0.0.1:8000";

function CreateCampaign({ onCreated }) {
  // Store the values entered into the campaign form.
  const [name, setName] = useState("");
  const [channel, setChannel] = useState("search");
  const [budget, setBudget] = useState("");
  const [clientId, setClientId] = useState("1");

  // Track form submission status and API errors.
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  // Submit the new campaign to the FastAPI backend.
  async function handleSubmit(event) {
    event.preventDefault();

    setLoading(true);
    setError("");
    setSuccess("");

    try {
      // Build the request body expected by CampaignCreate.
      const campaignData = {
        name: name.trim(),
        channel,
        budget: Number(budget),
        client_id: Number(clientId)
      };

      // Send the campaign creation request.
      const response = await fetch(`${API_URL}/api/campaigns`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify(campaignData)
      });

      // Read the backend response.
      const data = await response.json();

      // Display validation or server errors.
      if (!response.ok) {
        throw new Error(
          data.detail?.[0]?.msg || "Unable to create campaign."
        );
      }

      // Clear the form after successful creation.
      setName("");
      setChannel("search");
      setBudget("");
      setClientId("1");

      setSuccess(`Campaign "${data.name}" created successfully.`);

      // Notify the parent dashboard so it can refresh its data.
      if (onCreated) {
        onCreated(data);
      }

    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="create-campaign-section">
      <div className="create-campaign-heading">
        <div>
          <h2>Create Campaign</h2>
          <p>Add a new advertising campaign to your workspace.</p>
        </div>
      </div>

      <form className="create-campaign-form" onSubmit={handleSubmit}>
        {/* Campaign name input. */}
        <div className="form-group">
          <label htmlFor="campaign-name">Campaign name</label>
          <input
            id="campaign-name"
            type="text"
            placeholder="e.g. Spring Search Campaign"
            value={name}
            onChange={(event) => setName(event.target.value)}
            required
          />
        </div>

        {/* Channel selection. */}
        <div className="form-group">
          <label htmlFor="campaign-channel">Advertising channel</label>
          <select
            id="campaign-channel"
            value={channel}
            onChange={(event) => setChannel(event.target.value)}
            required
          >
            <option value="search">Search</option>
            <option value="youtube">YouTube</option>
            <option value="display">Display</option>
          </select>
        </div>

        {/* Campaign budget input. */}
        <div className="form-group">
          <label htmlFor="campaign-budget">Budget ($)</label>
          <input
            id="campaign-budget"
            type="number"
            min="0.01"
            step="0.01"
            placeholder="10000"
            value={budget}
            onChange={(event) => setBudget(event.target.value)}
            required
          />
        </div>

        {/* Client ID input. */}
        <div className="form-group">
          <label htmlFor="campaign-client">Client ID</label>
          <input
            id="campaign-client"
            type="number"
            min="1"
            value={clientId}
            onChange={(event) => setClientId(event.target.value)}
            required
          />
        </div>

        {/* Submit the form to the backend. */}
        <button
          type="submit"
          className="create-campaign-button"
          disabled={loading}
        >
          {loading ? "Creating..." : "Create Campaign"}
        </button>

        {/* Display success or error feedback. */}
        {success && <p className="success-message">{success}</p>}
        {error && <p className="error-message">{error}</p>}
      </form>
    </section>
  );
}

export default CreateCampaign;
