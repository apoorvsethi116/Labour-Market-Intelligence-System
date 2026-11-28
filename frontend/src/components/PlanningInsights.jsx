import { useMemo, useState } from "react";
import {
  Activity, AlertTriangle, CheckCircle2, Eye, TrendingDown, TrendingUp,
  MapPin, Layers3, CalendarRange, ClipboardList, Lightbulb, ShieldCheck,
  ArrowRight, BookOpen, Users, Target
} from "lucide-react";
import {
  ResponsiveContainer, LineChart, Line, XAxis, YAxis, CartesianGrid,
  Tooltip, BarChart, Bar
} from "recharts";

const priorities = [
  { name: "HIGH", color: "#D98A75", icon: AlertTriangle },
  { name: "MEDIUM", color: "#D8AD62", icon: Eye },
  { name: "MONITOR", color: "#65A9A0", icon: CheckCircle2 },
];

const trends = [
  { name: "INCREASING", color: "#55A88D", icon: TrendingUp },
  { name: "STABLE", color: "#78A8CE", icon: Activity },
  { name: "DECREASING", color: "#D18A83", icon: TrendingDown },
];

const number = (value) => {
  const parsed = Number(value);
  return Number.isFinite(parsed) ? parsed : 0;
};

const formatNumber = (value) =>
  Math.round(number(value)).toLocaleString("en-IN");

const titleCase = (value = "") =>
  String(value).toLowerCase().replace(/\b\w/g, (letter) => letter.toUpperCase());

const readNumber = (record, keys) => {
  for (const key of keys) {
    if (record?.[key] !== undefined && record?.[key] !== null && record?.[key] !== "") {
      const parsed = Number(record[key]);
      if (Number.isFinite(parsed)) return parsed;
    }
  }
  return 0;
};

const readText = (record, keys, fallback = "") => {
  for (const key of keys) {
    if (record?.[key] !== undefined && record?.[key] !== null && String(record[key]).trim()) {
      return String(record[key]);
    }
  }
  return fallback;
};

const getGapEvidence = (record) => {
  const occupationGap = readNumber(record, [
    "local_occupation_alignment_gap_skills",
    "occupation_alignment_gap_skills",
    "occupation_gap_skills",
    "occupation_skill_gaps",
  ]);
  const sectorGap = readNumber(record, [
    "no_sector_course_coverage",
    "sector_gap_skills",
    "sector_skill_gap_count",
    "uncovered_sector_skills",
  ]);
  const exactCourses = readNumber(record, [
    "exact_occupation_courses",
    "exact_occupation_course_count",
    "exact_course_coverage",
  ]);
  return { occupationGap, sectorGap, exactCourses };
};

const buildActionableInsights = (records) => {
  const results = [];

  records.forEach((record) => {
    const priority = String(record.planning_priority || "MONITOR").toUpperCase();
    const trend = String(record.demand_trend || "STABLE").toUpperCase();
    const demand = number(record.average_monthly_demand);
    const { occupationGap, sectorGap, exactCourses } = getGapEvidence(record);
    const city = record.city || "Selected city";
    const sector = record.sector || "Selected sector";
    const occupation = record.occupation || "Selected occupation";
    const gapTotal = occupationGap + sectorGap;

    // Recommendations are decision-support prompts based only on available model outputs.
    if (priority === "HIGH" || gapTotal > 0) {
      let title = "Review local training alignment";
      let action =
        "Ask local training providers to map their current course modules against the skills required for this occupation.";
      let reason =
        "The recommendation engine has flagged this occupation-city combination for closer review.";

      if (sectorGap > 0) {
        title = "Investigate a potential sector training gap";
        action =
          "Check whether an appropriate sector course can be made accessible locally. Consult employers and training providers before considering a new course.";
        reason = `${formatNumber(sectorGap)} skill record(s) have no matching sector-course coverage in the included dataset.`;
      } else if (occupationGap > 0) {
        title = "Review occupation-specific curriculum coverage";
        action =
          "Compare the existing local course curriculum with the occupation's demanded skills, then discuss targeted module updates with the training provider.";
        reason = `${formatNumber(occupationGap)} demanded skill record(s) lack exact occupation-specific course alignment in this city.`;
      } else if (exactCourses > 0) {
        title = "Validate whether existing training capacity is sufficient";
        action =
          "Review enrolment, seat availability, completion and placement information before expanding or changing the existing course.";
        reason = "The dataset shows exact occupation-course coverage, but the demand signal still warrants a capacity review.";
      }

      results.push({
        id: `${city}-${occupation}-alignment`,
        priority: priority === "HIGH" ? "HIGH" : "MEDIUM",
        category: "TRAINING ALIGNMENT",
        title,
        city,
        sector,
        occupation,
        demand,
        trend,
        reason,
        action,
        evidence: [
          `${formatNumber(demand)} average monthly predicted demand`,
          `${formatNumber(occupationGap)} occupation-alignment gap records`,
          `${formatNumber(sectorGap)} records without sector-course coverage`,
        ],
        owner: "State / District Skill Development planners with training providers",
      });
    }

    if (trend === "INCREASING") {
      results.push({
        id: `${city}-${occupation}-demand`,
        priority: priority === "HIGH" ? "HIGH" : "MEDIUM",
        category: "DEMAND TREND",
        title: "Validate rising occupational demand",
        city,
        sector,
        occupation,
        demand,
        trend,
        reason: "The model classifies the demand trend for this occupation-city combination as increasing.",
        action:
          "Validate the signal with recent employer requirements and local vacancy information. If confirmed, review whether current training capacity and course content are adequate.",
        evidence: [
          `${formatNumber(demand)} average monthly predicted demand`,
          "Model trend: Increasing",
        ],
        owner: "District planners and local employers",
      });
    }

    if (trend === "DECREASING") {
      results.push({
        id: `${city}-${occupation}-monitor`,
        priority: "MONITOR",
        category: "CAPACITY MONITORING",
        title: "Avoid premature training expansion",
        city,
        sector,
        occupation,
        demand,
        trend,
        reason: "The model classifies the demand trend for this occupation-city combination as decreasing.",
        action:
          "Monitor subsequent demand observations and consult employers before adding training seats or launching a new programme.",
        evidence: [
          `${formatNumber(demand)} average monthly predicted demand`,
          "Model trend: Decreasing",
        ],
        owner: "District planners and training institutions",
      });
    }
  });

  const rank = { HIGH: 0, MEDIUM: 1, MONITOR: 2 };
  const unique = Array.from(new Map(results.map((item) => [item.id, item])).values());
  return unique.sort(
    (a, b) =>
      rank[a.priority] - rank[b.priority] ||
      b.demand - a.demand ||
      a.city.localeCompare(b.city)
  );
};

export default function PlanningInsights({
  recommendations = [],
  forecasts = [],
  loading = false,
  selectedCity = null,
  selectedSector = "",
  selectedOccupation = "",
}) {
  const [forecastMetric, setForecastMetric] = useState("total");
  const [showAllActions, setShowAllActions] = useState(false);

  const priorityCounts = useMemo(
    () =>
      priorities.map((item) => ({
        ...item,
        count: recommendations.filter(
          (record) => String(record.planning_priority || "").toUpperCase() === item.name
        ).length,
      })),
    [recommendations]
  );

  const trendCounts = useMemo(
    () =>
      trends.map((item) => ({
        ...item,
        count: recommendations.filter(
          (record) => String(record.demand_trend || "").toUpperCase() === item.name
        ).length,
      })),
    [recommendations]
  );

  const highPriorityItems = useMemo(
    () =>
      recommendations
        .filter((record) => String(record.planning_priority || "").toUpperCase() === "HIGH")
        .sort((a, b) => number(b.average_monthly_demand) - number(a.average_monthly_demand))
        .slice(0, 6),
    [recommendations]
  );

  const actionableInsights = useMemo(
    () => buildActionableInsights(recommendations),
    [recommendations]
  );

  const forecastChartData = useMemo(() => {
    const grouped = {};
    forecasts.forEach((record) => {
      const period = record.forecast_period;
      if (!period) return;
      if (!grouped[period]) grouped[period] = { period, total: 0, records: 0 };
      grouped[period].total += number(record.predicted_demand);
      grouped[period].records += 1;
    });

    return Object.values(grouped)
      .sort((a, b) => a.period.localeCompare(b.period))
      .map((item) => ({
        ...item,
        average: item.records ? item.total / item.records : 0,
        label: new Date(`${item.period}-01T00:00:00`).toLocaleDateString("en-IN", {
          month: "short",
          year: "2-digit",
        }),
      }));
  }, [forecasts]);

  const citySummary = useMemo(() => {
    const grouped = {};
    recommendations.forEach((record) => {
      const city = record.city || "Unknown";
      if (!grouped[city]) {
        grouped[city] = { name: city, combinations: 0, high: 0, increasing: 0, demandTotal: 0 };
      }
      const item = grouped[city];
      item.combinations += 1;
      item.demandTotal += number(record.average_monthly_demand);
      if (String(record.planning_priority).toUpperCase() === "HIGH") item.high += 1;
      if (String(record.demand_trend).toUpperCase() === "INCREASING") item.increasing += 1;
    });
    return Object.values(grouped)
      .map((item) => ({
        ...item,
        averageDemand: item.combinations ? item.demandTotal / item.combinations : 0,
      }))
      .sort((a, b) => b.high - a.high || b.averageDemand - a.averageDemand);
  }, [recommendations]);

  const sectorSummary = useMemo(() => {
    const grouped = {};
    recommendations.forEach((record) => {
      const sector = record.sector || "Unknown";
      if (!grouped[sector]) {
        grouped[sector] = { name: sector, combinations: 0, high: 0, increasing: 0, demandTotal: 0 };
      }
      const item = grouped[sector];
      item.combinations += 1;
      item.demandTotal += number(record.average_monthly_demand);
      if (String(record.planning_priority).toUpperCase() === "HIGH") item.high += 1;
      if (String(record.demand_trend).toUpperCase() === "INCREASING") item.increasing += 1;
    });
    return Object.values(grouped)
      .map((item) => ({
        ...item,
        averageDemand: item.combinations ? item.demandTotal / item.combinations : 0,
      }))
      .sort((a, b) => b.averageDemand - a.averageDemand);
  }, [recommendations]);

  const maxPriority = Math.max(1, ...priorityCounts.map((item) => item.count));
  const maxTrend = Math.max(1, ...trendCounts.map((item) => item.count));
  const highCount = priorityCounts.find((item) => item.name === "HIGH")?.count || 0;
  const increasingCount = trendCounts.find((item) => item.name === "INCREASING")?.count || 0;
  const scopeLabel =
    [selectedCity, selectedSector, selectedOccupation].filter(Boolean).join(" · ") ||
    "All cities, sectors and occupations";
  const visibleActions = showAllActions ? actionableInsights : actionableInsights.slice(0, 5);

  if (loading) {
    return (
      <section className="planning-section">
        <div className="planning-empty glass">Loading planning intelligence...</div>
      </section>
    );
  }

  const actionStyles = {
    HIGH: { bg: "#FFF1ED", color: "#B85E4D", border: "#F1C7BC", label: "HIGH PRIORITY" },
    MEDIUM: { bg: "#FFF8E9", color: "#9A7028", border: "#EED9A9", label: "REVIEW" },
    MONITOR: { bg: "#EAF5F2", color: "#43877C", border: "#C8E5DE", label: "MONITOR" },
  };

  return (
    <section className="planning-section">
      <div className="planning-header">
        <div>
          <span className="eyebrow">PLANNING INTELLIGENCE</span>
          <h2>From forecasts to planning signals</h2>
          <p>Explore forecast demand, regional patterns and model-generated planning priorities.</p>
        </div>
        <div className="planning-record-count">{recommendations.length} combinations analysed</div>
      </div>

      <div className="planning-scope glass">
        <span className="planning-scope-label">CURRENT ANALYSIS SCOPE</span>
        <strong>{scopeLabel}</strong>
        <span>{forecasts.length} forecast records</span>
      </div>

      {recommendations.length === 0 && forecasts.length === 0 ? (
        <div className="planning-empty glass">
          No planning or forecast records match the selected filters. Try resetting one or more filters.
        </div>
      ) : (
        <>
          <div className="planning-kpi-grid">
            <article className="planning-kpi glass">
              <span>HIGH PRIORITY</span>
              <strong>{highCount}</strong>
              <small>Occupation-city combinations</small>
            </article>
            <article className="planning-kpi glass">
              <span>INCREASING DEMAND</span>
              <strong>{increasingCount}</strong>
              <small>Occupation-city combinations</small>
            </article>
            <article className="planning-kpi glass">
              <span>FORECAST RECORDS</span>
              <strong>{formatNumber(forecasts.length)}</strong>
              <small>Six-month forecast observations</small>
            </article>
          </div>

          <div className="planning-grid">
            <article className="planning-card glass">
              <div className="planning-card-heading">
                <div>
                  <h3>Planning priorities</h3>
                  <p>Priority classification by occupation and city</p>
                </div>
                <AlertTriangle size={19} />
              </div>
              <div className="planning-bars">
                {priorityCounts.map((item) => {
                  const Icon = item.icon;
                  return (
                    <div className="planning-bar-row" key={item.name}>
                      <div className="planning-bar-label">
                        <span><Icon size={15} />{item.name}</span>
                        <strong>{item.count}</strong>
                      </div>
                      <div className="planning-track">
                        <div className="planning-fill" style={{
                          width: `${(item.count / maxPriority) * 100}%`,
                          background: item.color,
                        }} />
                      </div>
                    </div>
                  );
                })}
              </div>
            </article>

            <article className="planning-card glass">
              <div className="planning-card-heading">
                <div>
                  <h3>Demand direction</h3>
                  <p>Distribution of forecast demand trends</p>
                </div>
                <TrendingUp size={19} />
              </div>
              <div className="planning-bars">
                {trendCounts.map((item) => {
                  const Icon = item.icon;
                  return (
                    <div className="planning-bar-row" key={item.name}>
                      <div className="planning-bar-label">
                        <span><Icon size={15} />{item.name}</span>
                        <strong>{item.count}</strong>
                      </div>
                      <div className="planning-track">
                        <div className="planning-fill" style={{
                          width: `${(item.count / maxTrend) * 100}%`,
                          background: item.color,
                        }} />
                      </div>
                    </div>
                  );
                })}
              </div>
            </article>
          </div>

          <article className="planning-card glass planning-forecast-card">
            <div className="planning-card-heading">
              <div>
                <span className="eyebrow">FORWARD LOOKING VIEW</span>
                <h3>Six-month demand outlook</h3>
                <p>Monthly forecast totals across the currently selected occupation-city combinations.</p>
              </div>
              <CalendarRange size={20} />
            </div>
            <div className="planning-chart-toolbar">
              <span>Forecast measure</span>
              <div className="planning-toggle">
                <button type="button" className={forecastMetric === "total" ? "active" : ""}
                  onClick={() => setForecastMetric("total")}>Total demand</button>
                <button type="button" className={forecastMetric === "average" ? "active" : ""}
                  onClick={() => setForecastMetric("average")}>Average per combination</button>
              </div>
            </div>
            {forecastChartData.length > 0 ? (
              <div className="planning-forecast-chart">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={forecastChartData} margin={{ top: 12, right: 18, left: 5, bottom: 5 }}>
                    <CartesianGrid stroke="#DCE8F2" strokeDasharray="4 5" vertical={false} />
                    <XAxis dataKey="label" tick={{ fill: "#718BA4", fontSize: 11 }} />
                    <YAxis allowDecimals={false} tick={{ fill: "#718BA4", fontSize: 11 }} />
                    <Tooltip formatter={(value) => [
                      number(value).toLocaleString("en-IN", { maximumFractionDigits: 1 }),
                      forecastMetric === "total" ? "Total predicted demand" : "Average predicted demand",
                    ]} />
                    <Line type="monotone" dataKey={forecastMetric}
                      name={forecastMetric === "total" ? "Total predicted demand" : "Average predicted demand"}
                      stroke="#4C9BD1" strokeWidth={3} dot={{ r: 4, fill: "#4C9BD1" }}
                      activeDot={{ r: 6 }} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            ) : (
              <div className="planning-empty-inline">No forecast records match the current filters.</div>
            )}
            <p className="planning-chart-note">
              Forecast values are model outputs from synthetic demonstration data, not observed vacancies or official labour statistics.
            </p>
          </article>

          <div className="planning-grid">
            <article className="planning-card glass">
              <div className="planning-card-heading">
                <div>
                  <h3>Regional planning comparison</h3>
                  <p>Priority and demand indicators by city</p>
                </div>
                <MapPin size={19} />
              </div>
              {citySummary.length ? (
                <div className="planning-summary-list">
                  {citySummary.map((item) => (
                    <div className="planning-summary-row" key={item.name}>
                      <div className="planning-summary-main">
                        <strong>{titleCase(item.name)}</strong>
                        <span>{item.combinations} combinations</span>
                      </div>
                      <div className="planning-summary-values">
                        <span>{item.high} high priority</span>
                        <strong>{formatNumber(item.averageDemand)} avg. demand</strong>
                      </div>
                    </div>
                  ))}
                </div>
              ) : <div className="planning-empty-inline">No city summary available.</div>}
            </article>

            <article className="planning-card glass">
              <div className="planning-card-heading">
                <div>
                  <h3>Sector intelligence</h3>
                  <p>Average monthly demand and priority signals</p>
                </div>
                <Layers3 size={19} />
              </div>
              {sectorSummary.length ? (
                <div className="planning-sector-chart">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={sectorSummary} layout="vertical"
                      margin={{ top: 4, right: 18, left: 12, bottom: 4 }}>
                      <CartesianGrid stroke="#DCE8F2" strokeDasharray="4 5" horizontal={false} />
                      <XAxis type="number" tick={{ fill: "#718BA4", fontSize: 10 }} />
                      <YAxis type="category" dataKey="name" width={112}
                        tick={{ fill: "#607D98", fontSize: 10 }} />
                      <Tooltip formatter={(value) => [formatNumber(value), "Average monthly demand"]} />
                      <Bar dataKey="averageDemand" fill="#65A9DC" radius={[0, 7, 7, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              ) : <div className="planning-empty-inline">No sector summary available.</div>}
              <div className="planning-sector-notes">
                {sectorSummary.map((item) => (
                  <span key={item.name}>
                    {titleCase(item.name)}: {item.high} high · {item.increasing} increasing
                  </span>
                ))}
              </div>
            </article>
          </div>

          <article className="priority-list-card glass">
            <div className="planning-card-heading">
              <div>
                <span className="eyebrow">REVIEW REQUIRED</span>
                <h3>High-priority planning signals</h3>
                <p>Occupation-city combinations flagged by the recommendation engine, ranked by average monthly demand.</p>
              </div>
              <span className="priority-count">{highPriorityItems.length} shown</span>
            </div>
            {highPriorityItems.length > 0 ? (
              <div className="priority-list">
                {highPriorityItems.map((item, index) => (
                  <div className="priority-item" key={`${item.city}-${item.occupation}-${index}`}>
                    <div className="priority-rank">{String(index + 1).padStart(2, "0")}</div>
                    <div className="priority-details">
                      <strong>{item.occupation}</strong>
                      <span>{item.city} · {item.sector}</span>
                    </div>
                    <div className="priority-demand">
                      <strong>{formatNumber(item.average_monthly_demand)}</strong>
                      <span>Avg. monthly demand</span>
                    </div>
                    <span className="high-priority-label">HIGH</span>
                  </div>
                ))}
              </div>
            ) : <p className="planning-no-high">No HIGH priority combinations match these filters.</p>}
          </article>

          {/* New decision-support layer */}
          <article className="planning-card glass" style={{ marginTop: 24, padding: "26px 28px" }}>
            <div className="planning-card-heading" style={{ alignItems: "flex-start" }}>
              <div>
                <span className="eyebrow">DECISION SUPPORT · RULE-BASED</span>
                <h3 style={{ marginTop: 7 }}>Actionable intelligence</h3>
                <p>Suggested next steps generated from the selected demand and training-alignment signals.</p>
              </div>
              <div style={{
                width: 42, height: 42, borderRadius: 14, display: "grid", placeItems: "center",
                background: "#E4F1FB", color: "#398BC4", flexShrink: 0,
              }}>
                <Lightbulb size={21} />
              </div>
            </div>

            <div style={{
              display: "flex", flexWrap: "wrap", gap: 9, margin: "18px 0 20px",
              color: "#65819B", fontSize: 12,
            }}>
              <span style={{ padding: "7px 11px", borderRadius: 20, background: "#EAF3FA" }}>
                {actionableInsights.length} suggested actions
              </span>
              <span style={{ padding: "7px 11px", borderRadius: 20, background: "#EAF3FA" }}>
                Based on {recommendations.length} filtered combinations
              </span>
              <span style={{ padding: "7px 11px", borderRadius: 20, background: "#EAF3FA" }}>
                No LLM-generated claims
              </span>
            </div>

            {visibleActions.length > 0 ? (
              <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(min(100%, 330px), 1fr))", gap: 14 }}>
                {visibleActions.map((item) => {
                  const style = actionStyles[item.priority] || actionStyles.MONITOR;
                  return (
                    <div key={item.id} style={{
                      border: "1px solid #DCE8F2", borderRadius: 16, padding: 18,
                      background: "rgba(255,255,255,0.62)", minWidth: 0,
                    }}>
                      <div style={{ display: "flex", justifyContent: "space-between", gap: 10, alignItems: "center", marginBottom: 12 }}>
                        <span style={{ fontSize: 10, letterSpacing: "1.1px", color: "#6F91AD", fontWeight: 700 }}>
                          {item.category}
                        </span>
                        <span style={{
                          padding: "5px 9px", borderRadius: 20, background: style.bg,
                          color: style.color, border: `1px solid ${style.border}`,
                          fontSize: 9, fontWeight: 800, whiteSpace: "nowrap",
                        }}>{style.label}</span>
                      </div>
                      <h4 style={{ color: "#284F73", fontSize: 16, lineHeight: 1.4, margin: "0 0 5px" }}>
                        {item.title}
                      </h4>
                      <div style={{ color: "#7892AA", fontSize: 12, marginBottom: 13 }}>
                        {item.city} · {item.sector} · {item.occupation}
                      </div>

                      <div style={{ borderLeft: "3px solid #78AED4", paddingLeft: 12, marginBottom: 14 }}>
                        <div style={{ color: "#64829D", fontSize: 10, fontWeight: 700, letterSpacing: ".7px", marginBottom: 5 }}>
                          WHY THIS WAS FLAGGED
                        </div>
                        <p style={{ color: "#536F89", fontSize: 12, lineHeight: 1.6, margin: 0 }}>
                          {item.reason}
                        </p>
                      </div>

                      <div style={{ marginBottom: 14 }}>
                        <div style={{ color: "#64829D", fontSize: 10, fontWeight: 700, letterSpacing: ".7px", marginBottom: 7 }}>
                          SUGGESTED NEXT ACTION
                        </div>
                        <p style={{ color: "#345B7C", fontSize: 13, lineHeight: 1.65, margin: 0 }}>
                          {item.action}
                        </p>
                      </div>

                      <div style={{ display: "flex", flexWrap: "wrap", gap: 6, marginBottom: 13 }}>
                        {item.evidence.map((evidence) => (
                          <span key={evidence} style={{
                            background: "#EDF5FB", color: "#64819B", borderRadius: 7,
                            padding: "6px 8px", fontSize: 10,
                          }}>{evidence}</span>
                        ))}
                      </div>
                      <div style={{
                        borderTop: "1px solid #E4EDF4", paddingTop: 11, display: "flex",
                        alignItems: "center", gap: 7, color: "#718BA3", fontSize: 11,
                      }}>
                        <Users size={14} />
                        <span><strong style={{ color: "#55728D" }}>Suggested stakeholder:</strong> {item.owner}</span>
                      </div>
                    </div>
                  );
                })}
              </div>
            ) : (
              <div className="planning-empty-inline">
                No actionable signals match the current filters. Try viewing all cities or resetting the occupation and sector filters.
              </div>
            )}

            {actionableInsights.length > 5 && (
              <button type="button" onClick={() => setShowAllActions((value) => !value)}
                style={{
                  marginTop: 18, border: "1px solid #D5E5F1", background: "#F5FAFE",
                  color: "#367FB4", borderRadius: 10, padding: "10px 15px",
                  fontSize: 12, fontWeight: 700, cursor: "pointer",
                }}>
                {showAllActions ? "Show fewer actions" : `View all ${actionableInsights.length} actions`}
                <ArrowRight size={14} style={{ verticalAlign: "middle", marginLeft: 7 }} />
              </button>
            )}

            <div style={{
              display: "flex", gap: 9, alignItems: "flex-start", marginTop: 18,
              padding: 12, borderRadius: 10, background: "#F4F8FB", color: "#71879A",
              fontSize: 11, lineHeight: 1.55,
            }}>
              <ShieldCheck size={15} style={{ flexShrink: 0, marginTop: 1 }} />
              <span>
                These are rule-based planning prompts derived from synthetic demonstration data. They are not verified labour shortages or policy instructions. Validate with employers, training providers and current official data before taking action.
              </span>
            </div>
          </article>

          <p className="planning-disclaimer">
            Model-generated planning signals using synthetic demonstration data. These are prompts for human review, not verified labour shortages or automated policy decisions.
          </p>
        </>
      )}
    </section>
  );
}
