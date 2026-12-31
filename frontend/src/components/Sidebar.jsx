
import { useEffect, useState } from "react";

import {
  LayoutDashboard,
  Megaphone,
  ChartNoAxesCombined,
  MousePointerClick,
  Activity,
  Settings
} from "lucide-react";

// Each navigation item points to a section ID in the dashboard.
const navigation = [
  { label: "Overview", icon: LayoutDashboard, id: "overview" },
  { label: "Campaigns", icon: Megaphone, id: "campaigns" },
  { label: "Analytics", icon: ChartNoAxesCombined, id: "analytics" },
  { label: "Attribution", icon: MousePointerClick, id: "attribution" },
  { label: "Data Quality", icon: Activity, id: "data-quality" }
];

function Sidebar() {
  // Track which navigation item is currently active.
  const [activeSection, setActiveSection] = useState(
    window.location.hash.replace("#", "") || "overview"
  );

  // Update the active item when the URL hash changes.
  useEffect(() => {
    function handleHashChange() {
      const section = window.location.hash.replace("#", "");
      setActiveSection(section || "overview");
    }

    window.addEventListener("hashchange", handleHashChange);

    // Clean up the event listener when the component unmounts.
    return () => {
      window.removeEventListener("hashchange", handleHashChange);
    };
  }, []);

  return (
    <aside className="sidebar">

      {/* Brand logo and application name. */}
      <div className="sidebar-brand">
        <div className="brand-icon">A</div>
        <span>AdMetrics</span>
      </div>

      {/* Main workspace navigation. */}
      <div className="sidebar-section-label">
        WORKSPACE
      </div>

      <nav className="sidebar-nav">
        {navigation.map((item) => {
          const Icon = item.icon;

          return (
            <a
              href={`#${item.id}`}
              key={item.id}
              className={`nav-item ${
                activeSection === item.id ? "active" : ""
              }`}
              aria-current={
                activeSection === item.id ? "page" : undefined
              }
            >
              <Icon size={19} />
              <span>{item.label}</span>
            </a>
          );
        })}
      </nav>

      {/* Settings and workspace profile. */}
      <div className="sidebar-bottom">
        <a
          href="#settings"
          className={`nav-item ${
            activeSection === "settings" ? "active" : ""
          }`}
        >
          <Settings size={19} />
          <span>Settings</span>
        </a>

        <div className="workspace-profile">
          <div className="profile-avatar">N</div>
          <div>
            <strong>Workspace</strong>
            <small>AdTech Analytics</small>
          </div>
        </div>
      </div>

    </aside>
  );
}

export default Sidebar;
