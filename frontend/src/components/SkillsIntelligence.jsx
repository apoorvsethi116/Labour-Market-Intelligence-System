
import { useEffect, useMemo, useState } from "react";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
} from "recharts";
import {
  BrainCircuit,
  Search,
  GraduationCap,
  MapPin,
  Layers3,
  AlertCircle,
  CheckCircle2,
} from "lucide-react";

import { getSkillGaps } from "../services/api";

const coverageTypes = [
  "EXACT OCCUPATION COVERAGE",
  "LOCAL SECTOR COVERAGE",
  "SECTOR COVERAGE OUTSIDE CITY",
  "NO SECTOR COURSE COVERAGE",
];

const coverageColors = {
  "EXACT OCCUPATION COVERAGE": "#55A88D",
  "LOCAL SECTOR COVERAGE": "#78A8CE",
  "SECTOR COVERAGE OUTSIDE CITY": "#D8AD62",
  "NO SECTOR COURSE COVERAGE": "#D98A75",
};

const formatNumber = (value) =>
  Number(value || 0).toLocaleString("en-IN");

function SkillTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;

  return (
    <div className="chart-tooltip">
      <strong>{label}</strong>
      {payload.map((item) => (
        <div key={item.dataKey}>
          <span>{item.name || item.dataKey}</span>
          <b>{formatNumber(item.value)}</b>
        </div>
      ))}
    </div>
  );
}

export default function SkillsIntelligence({
  selectedCity,
  selectedSector,
  selectedOccupation,
}) {
  const [skillGaps, setSkillGaps] = useState([]);
const [currentPage, setCurrentPage] = useState(1);
const [pageSize, setPageSize] = useState(10);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [searchTerm, setSearchTerm] = useState("");
  const [coverageFilter, setCoverageFilter] = useState("");

  useEffect(() => {
    let active = true;

    async function loadSkillsData() {
      setLoading(true);
      setError("");

      try {
  const gapsResponse = await getSkillGaps();

  if (!active) return;

  setSkillGaps(gapsResponse.data.skill_gaps || []);
} catch (err) {
  console.error("Skills Intelligence API error:", err);

  if (active) {
    setError(
      "Unable to load skills intelligence. Check that the LMIS backend is running."
    );
  }
} finally {
  if (active) setLoading(false);
}
    }

    loadSkillsData();

    return () => {
      active = false;
    };
  }, []);

  const filteredGaps = useMemo(() => {
    return skillGaps.filter((item) => {
      const matchesCity =
        !selectedCity ||
        String(item.city).toLowerCase() === selectedCity.toLowerCase();

      const matchesSector =
        !selectedSector ||
        String(item.sector).toLowerCase() === selectedSector.toLowerCase();

      const matchesOccupation =
        !selectedOccupation ||
        String(item.occupation).toLowerCase() ===
          selectedOccupation.toLowerCase();

      const matchesCoverage =
        !coverageFilter || item.coverage_status === coverageFilter;

      const term = searchTerm.trim().toLowerCase();

      const matchesSearch =
        !term ||
        String(item.skill).toLowerCase().includes(term) ||
        String(item.occupation).toLowerCase().includes(term) ||
        String(item.sector).toLowerCase().includes(term) ||
        String(item.city).toLowerCase().includes(term);

      return (
        matchesCity &&
        matchesSector &&
        matchesOccupation &&
        matchesCoverage &&
        matchesSearch
      );
    });
  }, [
    skillGaps,
    selectedCity,
    selectedSector,
    selectedOccupation,
    coverageFilter,
    searchTerm,
  ]);

 const topSkills = useMemo(() => {
  const skillTotals = {};

  filteredGaps.forEach((item) => {
    const skill = item.skill;

    if (!skill) return;

    skillTotals[skill] =
      (skillTotals[skill] || 0) +
      Number(item.job_posting_count || 0);
  });

  return Object.entries(skillTotals)
    .map(([skill, job_posting_count]) => ({
      skill,
      job_posting_count,
    }))
    .sort(
      (a, b) =>
        b.job_posting_count - a.job_posting_count
    )
    .slice(0, 10);
}, [filteredGaps]);

const totalPages = Math.max(
  1,
  Math.ceil(filteredGaps.length / pageSize)
);

const paginatedGaps = useMemo(() => {
  const startIndex = (currentPage - 1) * pageSize;

  return filteredGaps.slice(
    startIndex,
    startIndex + pageSize
  );
}, [filteredGaps, currentPage, pageSize]);

const firstRecord =
  filteredGaps.length === 0
    ? 0
    : (currentPage - 1) * pageSize + 1;

const lastRecord = Math.min(
  currentPage * pageSize,
  filteredGaps.length
);

useEffect(() => {
  setCurrentPage(1);
}, [
  selectedCity,
  selectedSector,
  selectedOccupation,
  coverageFilter,
  searchTerm,
  pageSize,
]);

useEffect(() => {
  if (currentPage > totalPages) {
    setCurrentPage(totalPages);
  }
}, [currentPage, totalPages]);




const coverageSummary = useMemo(() => {
  return coverageTypes.map((status) => ({
    status,
    count: filteredGaps.filter(
      (item) => item.coverage_status === status
    ).length,
    color: coverageColors[status],
  }));
}, [filteredGaps]);


 

  const uniqueSkills = new Set(
    filteredGaps.map((item) => item.skill)
  ).size;

  const uniqueCities = new Set(
    filteredGaps.map((item) => item.city)
  ).size;

  const uncoveredCount = coverageSummary.find(
    (item) => item.status === "NO SECTOR COURSE COVERAGE"
  )?.count || 0;

  

  if (loading) {
    return (
      <div className="skills-loading glass">
        <BrainCircuit size={28} />
        <h3>Building skills intelligence...</h3>
        <p>Loading NLP skill demand and training coverage data.</p>
      </div>
    );
  }

  if (error) {
    return <div className="skills-error glass">{error}</div>;
  }

  return (
    <section className="skills-page">
      <div className="skills-page-header">
        <div>
          <span className="eyebrow">NLP & TRAINING INTELLIGENCE</span>
          <h1>Skills Intelligence</h1>
          <p>
            Discover employer-demanded skills and examine how current
            training-course curricula align with them.
          </p>
        </div>

        <div className="skills-data-tag">
          <span />
          SYNTHETIC DATA
        </div>
      </div>

      <div className="skills-context glass">
        <BrainCircuit size={17} />
        <span>
          {[
            selectedCity,
            selectedSector,
            selectedOccupation,
          ].filter(Boolean).join(" · ") || "National skills overview"}
        </span>
        <span className="skills-context-count">
          {filteredGaps.length} skill-gap records
        </span>
      </div>

      <div className="skills-kpi-grid">
        <article className="skills-kpi glass">
          <div className="skills-kpi-icon">
            <BrainCircuit size={19} />
          </div>
          <span>Unique demanded skills</span>
          <strong>{uniqueSkills}</strong>
          <small>Within current filters</small>
        </article>

        <article className="skills-kpi glass">
          <div className="skills-kpi-icon">
            <Layers3 size={19} />
          </div>
          <span>Skill-gap combinations</span>
          <strong>{filteredGaps.length}</strong>
          <small>Filtered analysis records</small>
        </article>

        <article className="skills-kpi glass">
          <div className="skills-kpi-icon">
            <MapPin size={19} />
          </div>
          <span>Cities represented</span>
          <strong>{uniqueCities}</strong>
          <small>In the filtered gap data</small>
        </article>

        <article className="skills-kpi glass">
          <div className="skills-kpi-icon">
            <AlertCircle size={19} />
          </div>
          <span>No sector course coverage</span>
          <strong>{uncoveredCount}</strong>
          <small>Skills requiring review</small>
        </article>
      </div>

      <div className="skills-charts-grid">
        <article className="skills-card glass">
          <div className="skills-card-heading">
            <div>
             <h3>Most demanded skills</h3>
<p>
  Top 10 skills based on your current geographic and occupational filters
</p>
            </div>
            <BrainCircuit size={19} />
          </div>

          <div className="skills-chart">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
               data={topSkills}
                layout="vertical"
                margin={{ top: 5, right: 18, left: 8, bottom: 5 }}
              >
                <CartesianGrid
                  stroke="#DCE8F2"
                  strokeDasharray="4 5"
                  horizontal={false}
                />
                <XAxis
                  type="number"
                  tick={{ fill: "#8298AD", fontSize: 10 }}
                  axisLine={false}
                  tickLine={false}
                />
                <YAxis
                  type="category"
                  dataKey="skill"
                  width={145}
                  tick={{ fill: "#607D98", fontSize: 10 }}
                  axisLine={false}
                  tickLine={false}
                />
                <Tooltip content={<SkillTooltip />} />
                <Bar
                  dataKey="job_posting_count"
                  name="Job posting count"
                  fill="#65A9DC"
                  radius={[0, 7, 7, 0]}
                  barSize={17}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
         <p className="skills-chart-note">
  Aggregated skill mentions from matching synthetic job-description records.
  Chart updates with the selected filters.
</p>
        </article>

        <article className="skills-card glass">
          <div className="skills-card-heading">
            <div>
              <h3>Training coverage landscape</h3>
              <p>Curriculum coverage status for filtered skill combinations</p>
            </div>
            <GraduationCap size={20} />
          </div>

          <div className="coverage-list">
            {coverageSummary.map((item) => (
              <div className="coverage-item" key={item.status}>
                <div className="coverage-item-heading">
                  <span>
                    <i style={{ background: item.color }} />
                    {item.status}
                  </span>
                  <strong>{item.count}</strong>
                </div>

                <div className="coverage-track">
                  <div
                    className="coverage-fill"
                    style={{
                      width: `${
                        filteredGaps.length
                          ? (item.count / filteredGaps.length) * 100
                          : 0
                      }%`,
                      background: item.color,
                    }}
                  />
                </div>
              </div>
            ))}
          </div>

          <div className="coverage-footnote">
            <CheckCircle2 size={15} />
            Coverage refers to course curriculum, not qualified worker supply.
          </div>
        </article>
      </div>

      <article className="skills-table-card glass">
        <div className="skills-card-heading skills-table-heading">
          <div>
            <span className="eyebrow">DETAILED ANALYSIS</span>
            <h3>Skill alignment explorer</h3>
            <p>
              Search skills and inspect their occupation and training
              curriculum coverage.
            </p>
          </div>
          <span className="skills-result-count">
            {filteredGaps.length} records
          </span>
        </div>

        <div className="skills-table-controls">
          <div className="skills-search">
            <Search size={16} />
            <input
              value={searchTerm}
              onChange={(event) => setSearchTerm(event.target.value)}
              placeholder="Search skill, occupation, city or sector..."
            />
          </div>

          <select
            value={coverageFilter}
            onChange={(event) => setCoverageFilter(event.target.value)}
          >
            <option value="">All coverage statuses</option>
            {coverageTypes.map((status) => (
              <option key={status} value={status}>
                {status}
              </option>
            ))}
          </select>
        </div>

        <div className="skills-table-wrap">
          <table className="skills-table">
            <thead>
              <tr>
                <th>SKILL</th>
                <th>OCCUPATION</th>
                <th>GEOGRAPHY</th>
                <th>JOB POSTINGS</th>
                <th>COURSE COVERAGE</th>
              </tr>
            </thead>

            
<tbody>
  {paginatedGaps.length > 0 ? (
    paginatedGaps.map((item, index) => (
      <tr
        key={`${item.city}-${item.occupation}-${item.skill}-${index}`}
      >
        <td className="skill-name">{item.skill}</td>
        <td>{item.occupation}</td>
        <td>
          <span>{item.city}</span>
          <small>{item.sector}</small>
        </td>
        <td>{formatNumber(item.job_posting_count)}</td>
        <td>
          <span
            className="coverage-status"
            style={{
              color:
                coverageColors[item.coverage_status] || "#607D98",
            }}
          >
            {item.coverage_status}
          </span>
        </td>
      </tr>
    ))
  ) : (
    <tr>
      <td colSpan="5" className="skills-empty-state">
        No matching skill records found. Try changing your filters.
      </td>
    </tr>
  )}
</tbody>

          </table>

         {filteredGaps.length > 0 && (
  <div className="skills-pagination">
    <div className="pagination-info">
      Showing <strong>{firstRecord}–{lastRecord}</strong> of{" "}
      <strong>{filteredGaps.length}</strong> records
    </div>

    <div className="pagination-controls">
      <label htmlFor="page-size">Rows:</label>

      <select
        id="page-size"
        value={pageSize}
        onChange={(event) => setPageSize(Number(event.target.value))}
      >
        <option value={10}>10</option>
        <option value={20}>20</option>
        <option value={50}>50</option>
      </select>

      <button
        type="button"
        disabled={currentPage === 1}
        onClick={() => setCurrentPage((page) => page - 1)}
      >
        Previous
      </button>

      <span className="page-number">
        {currentPage} / {totalPages}
      </span>

      <button
        type="button"
        disabled={currentPage === totalPages}
        onClick={() => setCurrentPage((page) => page + 1)}
      >
        Next
      </button>
    </div>
  </div>
)}
        </div>

       
      </article>

      <p className="skills-disclaimer">
        Synthetic demonstration data. Skill mentions are not verified
        vacancies, and course curriculum coverage does not establish
        the availability of qualified workers.
      </p>
    </section>
  );
}
