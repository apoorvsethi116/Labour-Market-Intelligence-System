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
  GraduationCap,
  CheckCircle2,
  AlertCircle,
  MapPin,
  Search,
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

const PAGE_SIZE = 10;
const formatNumber = (value) => Number(value || 0).toLocaleString("en-IN");

export default function TrainingAlignment({
  selectedCity,
  selectedSector,
  selectedOccupation,
}) {
  const [records, setRecords] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [search, setSearch] = useState("");
  const [currentPage, setCurrentPage] = useState(1);

  useEffect(() => {
    let active = true;

    async function loadData() {
      try {
        setLoading(true);
        setError("");
        const response = await getSkillGaps();

        if (active) {
          setRecords(response.data?.skill_gaps || []);
        }
      } catch (err) {
        console.error("Training Alignment API error:", err);
        if (active) {
          setError(
            "Unable to load training alignment data. Check that the LMIS backend is running."
          );
        }
      } finally {
        if (active) setLoading(false);
      }
    }

    loadData();
    return () => {
      active = false;
    };
  }, []);

  const filteredRecords = useMemo(() => {
    const term = search.trim().toLowerCase();

    return records.filter((item) => {
      const city = String(item.city || "").toLowerCase();
      const sector = String(item.sector || "").toLowerCase();
      const occupation = String(item.occupation || "").toLowerCase();
      const skill = String(item.skill || "").toLowerCase();

      return (
        (!selectedCity || city === selectedCity.toLowerCase()) &&
        (!selectedSector || sector === selectedSector.toLowerCase()) &&
        (!selectedOccupation ||
          occupation === selectedOccupation.toLowerCase()) &&
        (!term ||
          skill.includes(term) ||
          occupation.includes(term) ||
          city.includes(term) ||
          sector.includes(term))
      );
    });
  }, [records, selectedCity, selectedSector, selectedOccupation, search]);

  const coverageSummary = useMemo(
    () =>
      coverageTypes.map((status) => ({
        status,
        count: filteredRecords.filter(
          (item) => item.coverage_status === status
        ).length,
        color: coverageColors[status],
      })),
    [filteredRecords]
  );

  const total = filteredRecords.length;

  const uncoveredRecords = useMemo(
    () =>
      filteredRecords
        .filter(
          (item) =>
            item.coverage_status === "NO SECTOR COURSE COVERAGE"
        )
        .sort(
          (a, b) =>
            Number(b.job_posting_count || 0) -
            Number(a.job_posting_count || 0)
        ),
    [filteredRecords]
  );

  const uncoveredCount = uncoveredRecords.length;

  const citySummary = useMemo(() => {
    const grouped = {};

    filteredRecords.forEach((item) => {
      const city = item.city || "Unknown";

      if (!grouped[city]) {
        grouped[city] = {
          city,
          total: 0,
          exact: 0,
          local: 0,
          outsideCity: 0,
          uncovered: 0,
        };
      }

      const cityRecord = grouped[city];
      cityRecord.total += 1;

      if (item.coverage_status === "EXACT OCCUPATION COVERAGE") {
        cityRecord.exact += 1;
      } else if (item.coverage_status === "LOCAL SECTOR COVERAGE") {
        cityRecord.local += 1;
      } else if (
        item.coverage_status === "SECTOR COVERAGE OUTSIDE CITY"
      ) {
        cityRecord.outsideCity += 1;
      } else if (
        item.coverage_status === "NO SECTOR COURSE COVERAGE"
      ) {
        cityRecord.uncovered += 1;
      }
    });

    return Object.values(grouped).sort(
      (a, b) => b.uncovered - a.uncovered || b.total - a.total
    );
  }, [filteredRecords]);

  const totalPages = Math.max(
    1,
    Math.ceil(uncoveredCount / PAGE_SIZE)
  );

  const paginatedUncovered = useMemo(() => {
    const startIndex = (currentPage - 1) * PAGE_SIZE;
    return uncoveredRecords.slice(startIndex, startIndex + PAGE_SIZE);
  }, [uncoveredRecords, currentPage]);

  const firstRecord =
    uncoveredCount === 0 ? 0 : (currentPage - 1) * PAGE_SIZE + 1;
  const lastRecord = Math.min(currentPage * PAGE_SIZE, uncoveredCount);

  useEffect(() => {
    setCurrentPage(1);
  }, [selectedCity, selectedSector, selectedOccupation, search]);

  useEffect(() => {
    if (currentPage > totalPages) {
      setCurrentPage(totalPages);
    }
  }, [currentPage, totalPages]);

  if (loading) {
    return (
      <div className="skills-loading glass">
        <GraduationCap size={28} />
        <h3>Analysing training alignment...</h3>
        <p>Loading course curriculum coverage data.</p>
      </div>
    );
  }

  if (error) {
    return <div className="skills-error glass">{error}</div>;
  }

  return (
    <section className="training-page">
      <div className="skills-page-header">
        <div>
          <span className="eyebrow">CURRICULUM & SKILL ALIGNMENT</span>
          <h1>Training Alignment</h1>
          <p>
            Examine how training-course curricula align with
            employer-demanded skills across locations and occupations.
          </p>
        </div>
        <div className="skills-data-tag">
          <span />
          SYNTHETIC DATA
        </div>
      </div>

      <div className="skills-context glass">
        <GraduationCap size={17} />
        <span>
          {[
            selectedCity,
            selectedSector,
            selectedOccupation,
          ].filter(Boolean).join(" · ") || "National training alignment"}
        </span>
        <span className="skills-context-count">
          {total} combinations analysed
        </span>
      </div>

      <div className="skills-kpi-grid">
        {coverageSummary.map((item) => (
          <article className="skills-kpi glass" key={item.status}>
            <div className="skills-kpi-icon">
              {item.status === "NO SECTOR COURSE COVERAGE" ? (
                <AlertCircle size={19} />
              ) : (
                <CheckCircle2 size={19} />
              )}
            </div>
            <span>{item.status}</span>
            <strong>{formatNumber(item.count)}</strong>
            <small>
              {total
                ? `${((item.count / total) * 100).toFixed(1)}% of filtered records`
                : "No matching records"}
            </small>
          </article>
        ))}
      </div>

      <div className="skills-charts-grid">
        <article className="skills-card glass">
          <div className="skills-card-heading">
            <div>
              <h3>Curriculum coverage distribution</h3>
              <p>Demanded skill combinations by coverage category</p>
            </div>
            <GraduationCap size={20} />
          </div>
          <div className="skills-chart">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={coverageSummary}
                margin={{ top: 10, right: 15, left: 5, bottom: 45 }}
              >
                <CartesianGrid
                  stroke="#DCE8F2"
                  strokeDasharray="4 5"
                  vertical={false}
                />
                <XAxis
                  dataKey="status"
                  interval={0}
                  angle={-20}
                  textAnchor="end"
                  height={75}
                  tick={{ fill: "#607D98", fontSize: 9 }}
                />
                <YAxis
                  allowDecimals={false}
                  tick={{ fill: "#8298AD", fontSize: 10 }}
                />
                <Tooltip
                  formatter={(value) => [
                    formatNumber(value),
                    "Skill combinations",
                  ]}
                />
                <Bar
                  dataKey="count"
                  name="Skill combinations"
                  fill="#65A9DC"
                  radius={[7, 7, 0, 0]}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </article>

        <article className="skills-card glass">
          <div className="skills-card-heading">
            <div>
              <h3>City-wise alignment</h3>
              <p>Compare exact coverage and uncovered combinations</p>
            </div>
            <MapPin size={20} />
          </div>

          <div className="training-city-list">
            {citySummary.length > 0 ? (
              citySummary.map((city) => (
                <div className="training-city-row" key={city.city}>
                  <div className="training-city-heading">
                    <strong>{city.city}</strong>
                    <small>{city.total} combinations</small>
                  </div>

                  <div className="training-city-stats">
                    <span>
                      <CheckCircle2 size={13} />
                      {city.exact} exact
                    </span>
                    <span>
                      <AlertCircle size={13} />
                      {city.uncovered} uncovered
                    </span>
                  </div>

                  <div
                    className="training-city-bar"
                    title={`${city.exact} exact, ${city.uncovered} uncovered, ${city.local} local sector, ${city.outsideCity} outside-city sector`}
                  >
                    <div
                      className="training-city-exact"
                      style={{
                        width: `${
                          city.total ? (city.exact / city.total) * 100 : 0
                        }%`,
                      }}
                    />
                    <div
                      className="training-city-uncovered"
                      style={{
                        width: `${
                          city.total
                            ? (city.uncovered / city.total) * 100
                            : 0
                        }%`,
                      }}
                    />
                  </div>
                </div>
              ))
            ) : (
              <p>No city data for these filters.</p>
            )}
          </div>

          <div className="coverage-footnote">
            <CheckCircle2 size={15} />
            Counts represent curriculum coverage categories, not worker supply.
          </div>
        </article>
      </div>

      <article className="skills-card glass training-guidance">
        <div className="skills-card-heading">
          <div>
            <span className="eyebrow">PLANNING CONSIDERATION</span>
            <h3>What should planners investigate?</h3>
          </div>
          <GraduationCap size={20} />
        </div>

        <div className="training-guidance-grid">
          <div>
            <strong>Exact occupation coverage</strong>
            <p>
              Review whether the existing course capacity and curriculum
              remain aligned with the occupation's demand.
            </p>
          </div>
          <div>
            <strong>Coverage outside the city</strong>
            <p>
              Investigate geographic accessibility, delivery options,
              and whether local training provision needs review.
            </p>
          </div>
          <div>
            <strong>No sector course coverage</strong>
            <p>
              Review whether a relevant course or curriculum update
              may be required for the demanded skill.
            </p>
          </div>
        </div>
      </article>

      <article className="skills-table-card glass">
        <div className="skills-card-heading skills-table-heading">
          <div>
            <span className="eyebrow">PLANNING REVIEW</span>
            <h3>Skills without sector course coverage</h3>
            <p>
              Review demanded skills with no matching course curriculum
              identified in their sector.
            </p>
          </div>
          <span className="skills-result-count">
            {formatNumber(uncoveredCount)} records
          </span>
        </div>

        <div className="skills-table-controls">
          <div className="skills-search">
            <Search size={16} />
            <input
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Search skill, occupation, city or sector..."
            />
          </div>
        </div>

        <div className="skills-table-wrap">
          <table className="skills-table">
            <thead>
              <tr>
                <th>SKILL</th>
                <th>OCCUPATION</th>
                <th>CITY</th>
                <th>SECTOR</th>
                <th>JOB POSTINGS</th>
              </tr>
            </thead>
            <tbody>
              {paginatedUncovered.length > 0 ? (
                paginatedUncovered.map((item, index) => (
                  <tr
                    key={`${item.city}-${item.occupation}-${item.skill}-${index}`}
                  >
                    <td className="skill-name">{item.skill}</td>
                    <td>{item.occupation}</td>
                    <td>{item.city}</td>
                    <td>{item.sector}</td>
                    <td>{formatNumber(item.job_posting_count)}</td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan="5" className="skills-empty-state">
                    No uncovered skills match your current filters.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        {uncoveredCount > 0 && (
          <div className="skills-pagination">
            <div className="pagination-info">
              Showing <strong>{firstRecord}–{lastRecord}</strong> of{" "}
              <strong>{formatNumber(uncoveredCount)}</strong> uncovered records
            </div>

            <div className="pagination-controls">
              <button
                type="button"
                disabled={currentPage === 1}
                onClick={() =>
                  setCurrentPage((page) => Math.max(1, page - 1))
                }
              >
                Previous
              </button>
              <span className="page-number">
                {currentPage} / {totalPages}
              </span>
              <button
                type="button"
                disabled={currentPage === totalPages}
                onClick={() =>
                  setCurrentPage((page) =>
                    Math.min(totalPages, page + 1)
                  )
                }
              >
                Next
              </button>
            </div>
          </div>
        )}
      </article>

      <p className="skills-disclaimer">
        Synthetic demonstration data. Coverage indicates whether a skill
        appears in the supplied course curricula. It does not establish
        training quality, graduate proficiency, or qualified worker supply.
      </p>
    </section>
  );
}
