
import { Search, Bell, CalendarDays } from "lucide-react";

function Header() {
  return (
    <header className="dashboard-header">

      <div>
        <p className="breadcrumb">Workspace / Overview</p>
        <h1>Overview</h1>
        <p className="header-subtitle">
          Monitor your advertising performance.
        </p>
      </div>

      <div className="header-actions">
        <button className="icon-button" aria-label="Search">
          <Search size={19} />
        </button>

        <button className="icon-button" aria-label="Notifications">
          <Bell size={19} />
        </button>

        <button className="date-button">
          <CalendarDays size={17} />
          Last 30 days
        </button>
      </div>

    </header>
  );
}

export default Header;
