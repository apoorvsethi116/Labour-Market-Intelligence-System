import TrainingAlignment from "./components/TrainingAlignment";
import IndiaMap from "./components/IndiaMap";
import DemandAnalytics from "./components/DemandAnalytics";
import PlanningInsights from "./components/PlanningInsights";

import SkillsIntelligence from "./components/SkillsIntelligence";
import { useEffect, useMemo, useState } from "react";

import {
  Activity,
  ArrowUpRight,
  BarChart3,
  BrainCircuit,
  BriefcaseBusiness,
  ChevronDown,
  GraduationCap,
  LayoutDashboard,
  Map,
  MapPinned,
  Menu,
  Search,
  Settings,
  ShieldCheck,
  Sparkles,
  TrendingUp,
  RotateCcw,
} from "lucide-react";


import {
  getHealth,
  getOverview,
  getForecasts,
  getRecommendations,
} from "./services/api";

// Sidebar navigation
const navigation = [
  { label: "Overview", icon: LayoutDashboard },
  { label: "Demand Intelligence", icon: TrendingUp },
  { label: "Skills Intelligence", icon: BrainCircuit },
  { label: "Training Alignment", icon: GraduationCap },
  { label: "Planning Insights", icon: BarChart3 },
];

function App() {
  // Dashboard state
  const [overview, setOverview] = useState(null);
  const [error, setError] = useState("");
  const [systemStatus, setSystemStatus] = useState("checking");

  // Navigation state
  const [activePage, setActivePage] = useState("Overview");
  const [sidebarOpen, setSidebarOpen] = useState(true);

  // Global filters
  const [selectedCity, setSelectedCity] = useState(null);
  const [selectedSector, setSelectedSector] = useState("");
  const [selectedOccupation, setSelectedOccupation] = useState("");

  // Forecast state
  const [allForecasts, setAllForecasts] = useState([]);
  const [forecastLoading, setForecastLoading] = useState(false);

  // Recommendation state
  const [recommendations, setRecommendations] = useState([]);
  const [recommendationsLoading, setRecommendationsLoading] =
    useState(false);

  // Verify backend availability independently from dashboard data loading.
  useEffect(() => {
    let active = true;

    getHealth()
      .then(() => {
        if (active) setSystemStatus("online");
      })
      .catch(() => {
        if (active) setSystemStatus("offline");
      });

    return () => {
      active = false;
    };
  }, []);

  // Fetch overview
  useEffect(() => {
    let active = true;

    getOverview()
      .then((response) => {
        if (!active) return;
        setOverview(response.data);
        setError("");
      })
      .catch((err) => {
        console.error("Overview API error:", err);

        if (active) {
          setError("Unable to connect to the LMIS backend.");
        }
      });

    return () => {
      active = false;
    };
  }, []);

  // Fetch all forecast records once
  useEffect(() => {
    let active = true;

    async function loadForecasts() {
      setForecastLoading(true);

      try {
        const response = await getForecasts();

        if (active) {
          setAllForecasts(response.data.forecasts || []);
        }
      } catch (err) {
        console.error("Forecast API error:", err);

        if (active) {
          setAllForecasts([]);
          setError("Unable to load forecast data.");
        }
      } finally {
        if (active) {
          setForecastLoading(false);
        }
      }
    }

    loadForecasts();

    return () => {
      active = false;
    };
  }, []);

  // Fetch recommendations whenever filters change
  useEffect(() => {
    let active = true;

    async function loadRecommendations() {
      setRecommendationsLoading(true);

      const params = {};

      if (selectedCity) params.city = selectedCity;
      if (selectedSector) params.sector = selectedSector;
      if (selectedOccupation) params.occupation = selectedOccupation;

      try {
        const response = await getRecommendations(params);

        if (active) {
          setRecommendations(
            response.data.recommendations || []
          );
        }
      } catch (err) {
        console.error("Recommendations API error:", err);

        if (active) {
          setRecommendations([]);
        }
      } finally {
        if (active) {
          setRecommendationsLoading(false);
        }
      }
    }

    loadRecommendations();

    return () => {
      active = false;
    };
  }, [selectedCity, selectedSector, selectedOccupation]);

  // Apply global filters to forecasts
  const cityForecasts = useMemo(() => {
    return allForecasts.filter((item) => {
      const matchesCity =
        !selectedCity ||
        String(item.city).toLowerCase() ===
          selectedCity.toLowerCase();

      const matchesSector =
        !selectedSector ||
        String(item.sector).toLowerCase() ===
          selectedSector.toLowerCase();

      const matchesOccupation =
        !selectedOccupation ||
        String(item.occupation).toLowerCase() ===
          selectedOccupation.toLowerCase();

      return (
        matchesCity &&
        matchesSector &&
        matchesOccupation
      );
    });
  }, [
    allForecasts,
    selectedCity,
    selectedSector,
    selectedOccupation,
  ]);

  // Build filter options from actual forecast data
  const cities = useMemo(
    () =>
      [...new Set(allForecasts.map((item) => item.city))]
        .filter(Boolean)
        .sort(),
    [allForecasts]
  );

  const sectors = useMemo(
    () =>
      [...new Set(allForecasts.map((item) => item.sector))]
        .filter(Boolean)
        .sort(),
    [allForecasts]
  );

  const occupations = useMemo(
    () =>
      [...new Set(allForecasts.map((item) => item.occupation))]
        .filter(Boolean)
        .sort(),
    [allForecasts]
  );

  // Reset all filters
  const resetFilters = () => {
    setSelectedCity(null);
    setSelectedSector("");
    setSelectedOccupation("");
  };

  // Dashboard metrics
  const metrics = [
    {
      label: "Occupation-city combinations",
      value:
        overview?.total_occupation_city_combinations ?? "—",
      icon: BriefcaseBusiness,
      note: "Analysed combinations",
    },
    {
      label: "Cities covered",
      value: overview?.total_cities ?? "—",
      icon: MapPinned,
      note: "Across the dataset",
    },
    {
      label: "Sectors monitored",
      value: overview?.total_sectors ?? "—",
      icon: Activity,
      note: "Industry categories",
    },
    {
      label: "Average monthly demand",
      value: overview
        ? Math.round(
            overview.average_monthly_demand
          ).toLocaleString("en-IN")
        : "—",
      icon: TrendingUp,
      note: "Synthetic demand proxy",
    },
  ];

  // Forecast calculations
  const forecastRecordCount = cityForecasts.length;

  const occupationCount = new Set(
    cityForecasts.map((item) => item.occupation)
  ).size;

  const totalPredictedDemand = cityForecasts.reduce(
    (total, item) =>
      total + Number(item.predicted_demand || 0),
    0
  );

  // Forecast records represent six months per occupation-city combination
  const averageMonthlyDemand =
    cityForecasts.length > 0
      ? totalPredictedDemand / 6
      : 0;

  // Group forecasts by occupation
  const occupationDemand = {};

  cityForecasts.forEach((item) => {
    const occupation = item.occupation;

    if (!occupationDemand[occupation]) {
      occupationDemand[occupation] = [];
    }

    occupationDemand[occupation].push(
      Number(item.predicted_demand || 0)
    );
  });

  // Highest average predicted occupation
  const topOccupation = Object.entries(occupationDemand)
    .map(([name, values]) => ({
      name,
      average:
        values.reduce((sum, value) => sum + value, 0) /
        values.length,
    }))
    .sort((a, b) => b.average - a.average)[0];

  return (
    <div className="app-shell">

      {/* Sidebar */}
      <aside
        className={`sidebar ${
          sidebarOpen ? "" : "collapsed"
        }`}
      >
        <div className="brand">
          <div className="brand-icon">
            <Activity size={23} />
          </div>

          {sidebarOpen && (
            <div>
              <h2>
                LMIS<span>.</span>
              </h2>
              <small>INDIA INTELLIGENCE</small>
            </div>
          )}
        </div>

        {sidebarOpen && (
          <p className="nav-heading">WORKSPACE</p>
        )}

        <nav className="navigation">
          {navigation.map(({ label, icon: Icon }) => (
            <button
              key={label}
              className={`nav-item ${
                activePage === label ? "active" : ""
              }`}
              onClick={() => setActivePage(label)}
              title={label}
            >
              <Icon size={19} />

              {sidebarOpen && <span>{label}</span>}

              {activePage === label && (
                <span className="active-dot" />
              )}
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <button className="nav-item">
            <Settings size={19} />
            {sidebarOpen && <span>Settings</span>}
          </button>

          <div className="profile">
            <div className="profile-avatar">LM</div>

            {sidebarOpen && (
              <div>
                <strong>LMIS Analyst</strong>
                <small>Planning workspace</small>
              </div>
            )}
          </div>
        </div>
      </aside>

      {/* Main content */}
      <main className="main-content">

        {/* Top navigation */}
        <header className="topbar">
          <div className="topbar-left">
            <button
              className="icon-button"
              onClick={() => setSidebarOpen(!sidebarOpen)}
              aria-label="Toggle sidebar"
            >
              <Menu size={20} />
            </button>

            <div className="breadcrumb">
              India <span>/</span> {activePage}
            </div>
          </div>

          <div className="topbar-right">
            <div
              className={`status-pill status-${systemStatus}`}
              role="status"
              aria-live="polite"
            >
              <span className="status-dot" />
              {systemStatus === "online"
                ? "SYSTEM ONLINE"
                : systemStatus === "offline"
                  ? "BACKEND OFFLINE"
                  : "CONNECTING"}
            </div>

            <button
              className="icon-button"
              aria-label="Search"
            >
              <Search size={19} />
            </button>

            <button
              className="icon-button"
              aria-label="More options"
            >
              <ChevronDown size={17} />
            </button>
          </div>
        </header>

        {/* Dashboard content */}
        <div className="dashboard">

           {/* Global filters */}
              <section className="global-filters glass">
                <div className="filter-heading">
                  <div>
                    <span className="eyebrow">
                      EXPLORE THE DATA
                    </span>
                    <h3>Intelligence filters</h3>
                  </div>

                  <button
                    className="reset-filters"
                    onClick={resetFilters}
                  >
                    <RotateCcw size={14} />
                    Reset all
                  </button>
                </div>

                <div className="filter-controls">

                  <div className="filter-field">
                    <label htmlFor="city-filter">
                      GEOGRAPHY
                    </label>

                    <select
                      id="city-filter"
                      value={selectedCity || ""}
                      onChange={(e) =>
                        setSelectedCity(e.target.value || null)
                      }
                    >
                      <option value="">All cities</option>

                      {cities.map((city) => (
                        <option key={city} value={city}>
                          {city}
                        </option>
                      ))}
                    </select>
                  </div>

                  <div className="filter-field">
                    <label htmlFor="sector-filter">
                      INDUSTRY SECTOR
                    </label>

                    <select
                      id="sector-filter"
                      value={selectedSector}
                      onChange={(e) =>
                        setSelectedSector(e.target.value)
                      }
                    >
                      <option value="">All sectors</option>

                      {sectors.map((sector) => (
                        <option key={sector} value={sector}>
                          {sector}
                        </option>
                      ))}
                    </select>
                  </div>

                  <div className="filter-field">
                    <label htmlFor="occupation-filter">
                      OCCUPATION
                    </label>

                    <select
                      id="occupation-filter"
                      value={selectedOccupation}
                      onChange={(e) =>
                        setSelectedOccupation(e.target.value)
                      }
                    >
                      <option value="">All occupations</option>

                      {occupations.map((occupation) => (
                        <option
                          key={occupation}
                          value={occupation}
                        >
                          {occupation}
                        </option>
                      ))}
                    </select>
                  </div>

                </div>

                <div className="filter-footer">
                  <span>
                    <span className="filter-active-dot" />

                    {forecastLoading
                      ? "Loading intelligence data..."
                      : `${cityForecasts.length} forecast records match your filters`}
                  </span>

                  <span>
                    Filters update the dashboard instantly
                  </span>
                </div>
              </section>


{activePage === "Skills Intelligence" ? (
  <SkillsIntelligence
    selectedCity={selectedCity}
    selectedSector={selectedSector}
    selectedOccupation={selectedOccupation}
  />
) : activePage === "Training Alignment" ? (
  <TrainingAlignment
    selectedCity={selectedCity}
    selectedSector={selectedSector}
    selectedOccupation={selectedOccupation}
  />
) : activePage === "Planning Insights" ? (
  <PlanningInsights
    recommendations={recommendations}
    forecasts={cityForecasts}
    loading={recommendationsLoading}
    selectedCity={selectedCity}
    selectedSector={selectedSector}
    selectedOccupation={selectedOccupation}
  />
) : activePage === "Demand Intelligence" ? (
  <DemandAnalytics
    forecasts={cityForecasts}
    loading={forecastLoading}
  />
)  : (
            <>

              {/* Welcome section */}
              <section className="welcome-row">
                <div>
                  <div className="eyebrow">
                    <Sparkles size={14} />
                    LABOUR MARKET INTELLIGENCE
                  </div>

                  <h1>
                    India, in <span>Focus.</span>
                  </h1>

                  <p>
                    Understand workforce demand, discover skill gaps
                    and support smarter training decisions.
                  </p>
                </div>

                <div className="date-label">
                  <ShieldCheck size={16} />
                  Intelligence workspace
                </div>
              </section>

              {/* Synthetic data disclosure */}
              <div className="data-banner">
                <span className="banner-dot" />

                SYNTHETIC DATA — DEMONSTRATION ENVIRONMENT

                <span className="banner-description">
                  Not official Indian labour-market statistics
                </span>
              </div>

              {error && (
                <div className="error-banner">
                  {error}
                </div>
              )}

             
              {/* Overview metrics */}
              <section className="metrics-grid">
                {metrics.map(
                  ({ label, value, icon: Icon, note }) => (
                    <article
                      className="metric-card glass"
                      key={label}
                    >
                      <div className="metric-top">
                        <span>{label}</span>

                        <div className="metric-icon">
                          <Icon size={19} />
                        </div>
                      </div>

                      <div className="metric-value">
                        {value}
                      </div>

                      <div className="metric-note">
                        <span className="note-dot" />
                        {note}
                      </div>
                    </article>
                  )
                )}
              </section>

              {/* Geospatial heading */}
              <section className="section-heading">
                <div>
                  <div className="eyebrow">
                    GEOSPATIAL OVERVIEW
                  </div>
                  <h2>Explore India's labour landscape</h2>
                </div>

                <button
                  className="outline-button"
                  onClick={resetFilters}
                >
                  <Map size={16} />
                  Explore map
                  <ArrowUpRight size={15} />
                </button>
              </section>

              {/* Map and city insights */}
              <section className="map-section">
                <IndiaMap
                  selectedCity={selectedCity}
                  onSelectCity={setSelectedCity}
                />

                <div className="map-insight glass-panel">
                  <span className="insight-label">
                    SELECTED GEOGRAPHY
                  </span>

                  <h3>
                    {selectedCity ||
                      "India — All covered cities"}
                  </h3>

                  <p>
                    Six-month occupational demand forecast
                    for the selected geography.
                  </p>

                  {forecastLoading ? (
                    <p className="muted">
                      Analysing forecast data...
                    </p>
                  ) : cityForecasts.length > 0 ? (
                    <>
                      <div className="insight-stat">
                        <span>
                          Average monthly predicted demand
                        </span>

                        <strong>
                          {Math.round(
                            averageMonthlyDemand
                          ).toLocaleString("en-IN")}
                        </strong>
                      </div>

                      <div className="insight-divider" />

                      <div className="insight-stat">
                        <span>Occupations tracked</span>
                        <strong>{occupationCount}</strong>
                      </div>

                      <div className="insight-divider" />

                      <div className="insight-stat">
                        <span>Forecast records</span>
                        <strong>{forecastRecordCount}</strong>
                      </div>

                      <div className="top-occupation">
                        <span className="insight-label">
                          HIGHEST FORECAST OCCUPATION
                        </span>

                        <h4>
                          {topOccupation?.name ||
                            "Not available"}
                        </h4>

                        <p>
                          Average monthly predicted demand:{" "}
                          <strong>
                            {topOccupation
                              ? Math.round(topOccupation.average)
                              : "—"}
                          </strong>
                        </p>
                      </div>

                      {selectedCity && (
                        <button
                          className="clear-selection"
                          onClick={() => setSelectedCity(null)}
                        >
                          View all cities
                        </button>
                      )}
                    </>
                  ) : (
                    <p className="muted">
                      No forecast data available.
                    </p>
                  )}

                  <p className="insight-disclaimer">
                    Synthetic forecast estimates, not verified vacancies.
                  </p>
                </div>
              </section>

              {/* Demand intelligence */}
              <DemandAnalytics
                forecasts={cityForecasts}
                cityName={selectedCity}
              />

              {/* Planning intelligence */}
            <PlanningInsights
  recommendations={recommendations}
  forecasts={cityForecasts}
  loading={recommendationsLoading}
  selectedCity={selectedCity}
  selectedSector={selectedSector}
  selectedOccupation={selectedOccupation}
/>

              {/* Footer */}
              <footer>
                <span>
                  LMIS · Labour Market Intelligence System
                </span>
                <span>
                  Demonstration environment · Synthetic dataset
                </span>
              </footer>

            </>
          )}
        </div>
      </main>
    </div>
  );
}

export default App;
