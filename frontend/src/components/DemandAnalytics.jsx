
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  BarChart,
  Bar,
} from "recharts";

const formatNumber = (value) =>
  Math.round(value).toLocaleString("en-IN");

const monthLabel = (period) => {
  const [year, month] = period.split("-");
  return new Date(Number(year), Number(month) - 1).toLocaleString(
    "en-IN",
    { month: "short" }
  );
};

function CustomTooltip({ active, payload, label }) {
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

export default function DemandAnalytics({ forecasts = [], cityName }) {
  // Aggregate predictions by month across all occupations.
  const monthlyTotals = Object.values(
    forecasts.reduce((groups, item) => {
      const period = item.forecast_period;

      if (!groups[period]) {
        groups[period] = {
          period,
          month: monthLabel(period),
          predictedDemand: 0,
        };
      }

      groups[period].predictedDemand += Number(
        item.predicted_demand || 0
      );

      return groups;
    }, {})
  ).sort((a, b) => a.period.localeCompare(b.period));

  // Calculate average predicted demand per occupation.
  const occupationTotals = Object.values(
    forecasts.reduce((groups, item) => {
      const name = item.occupation;

      if (!groups[name]) {
        groups[name] = {
          occupation: name,
          total: 0,
          months: 0,
        };
      }

      groups[name].total += Number(item.predicted_demand || 0);
      groups[name].months += 1;

      return groups;
    }, {})
  )
    .map((item) => ({
      occupation: item.occupation,
      average: item.total / item.months,
    }))
    .sort((a, b) => b.average - a.average)
    .slice(0, 5);

  // Calculate average predicted demand by sector.
  const sectorTotals = Object.values(
    forecasts.reduce((groups, item) => {
      const sector = item.sector;

      if (!groups[sector]) {
        groups[sector] = {
          sector,
          total: 0,
          months: 0,
        };
      }

      groups[sector].total += Number(item.predicted_demand || 0);
      groups[sector].months += 1;

      return groups;
    }, {})
  )
    .map((item) => ({
      sector: item.sector,
      average: item.total / item.months,
    }))
    .sort((a, b) => b.average - a.average);

  const hasData = forecasts.length > 0;

  if (!hasData) {
    return (
      <section className="demand-section">
        <div className="demand-header">
          <div>
            <span className="eyebrow">DEMAND INTELLIGENCE</span>
            <h2>Occupational demand outlook</h2>
          </div>
        </div>
        <div className="empty-chart glass">
          No forecast data is currently available.
        </div>
      </section>
    );
  }

  return (
    <section className="demand-section">
      <div className="demand-header">
        <div>
          <span className="eyebrow">DEMAND INTELLIGENCE</span>
          <h2>Occupational demand outlook</h2>
          <p>
            Six-month model forecast for{" "}
            <strong>{cityName || "all covered cities"}</strong>
          </p>
        </div>

        <div className="forecast-period">
          <span className="forecast-live-dot" />
          JAN — JUN 2026
        </div>
      </div>

      <div className="chart-grid">
        {/* Monthly demand trend */}
        <article className="chart-card glass chart-wide">
          <div className="chart-heading">
            <div>
              <h3>Demand trajectory</h3>
              <p>Total predicted demand across occupations by month</p>
            </div>
            <span className="chart-unit">MONTHLY TOTAL</span>
          </div>

          <div className="chart-container">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart
                data={monthlyTotals}
                margin={{ top: 15, right: 12, left: 0, bottom: 0 }}
              >
                <defs>
                  <linearGradient
                    id="demandGradient"
                    x1="0"
                    y1="0"
                    x2="0"
                    y2="1"
                  >
                    <stop offset="0%" stopColor="#65A9DC" stopOpacity={0.3} />
                    <stop offset="95%" stopColor="#65A9DC" stopOpacity={0.02} />
                  </linearGradient>
                </defs>

                <CartesianGrid
                  stroke="#DCE8F2"
                  strokeDasharray="4 5"
                  vertical={false}
                />

                <XAxis
                  dataKey="month"
                  tick={{ fill: "#8298AD", fontSize: 11 }}
                  axisLine={false}
                  tickLine={false}
                  dy={9}
                />

                <YAxis
                  tickFormatter={formatNumber}
                  tick={{ fill: "#8298AD", fontSize: 10 }}
                  axisLine={false}
                  tickLine={false}
                  width={48}
                />

                <Tooltip content={<CustomTooltip />} />

                <Area
                  type="monotone"
                  dataKey="predictedDemand"
                  name="Predicted demand"
                  stroke="#438FC8"
                  strokeWidth={3}
                  fill="url(#demandGradient)"
                  activeDot={{
                    r: 6,
                    fill: "#438FC8",
                    stroke: "#FFFFFF",
                    strokeWidth: 3,
                  }}
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </article>

        {/* Top occupations */}
        <article className="chart-card glass">
          <div className="chart-heading">
            <div>
              <h3>Top occupations</h3>
              <p>Highest average predicted demand</p>
            </div>
          </div>

          <div className="chart-container chart-small">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={occupationTotals}
                layout="vertical"
                margin={{ top: 5, right: 18, left: 5, bottom: 5 }}
              >
                <CartesianGrid
                  stroke="#DCE8F2"
                  strokeDasharray="4 5"
                  horizontal={false}
                />

                <XAxis
                  type="number"
                  tickFormatter={formatNumber}
                  tick={{ fill: "#8298AD", fontSize: 10 }}
                  axisLine={false}
                  tickLine={false}
                />

                <YAxis
                  type="category"
                  dataKey="occupation"
                  width={125}
                  tick={{ fill: "#607D98", fontSize: 10 }}
                  axisLine={false}
                  tickLine={false}
                />

                <Tooltip content={<CustomTooltip />} />

                <Bar
                  dataKey="average"
                  name="Average demand"
                  fill="#65A9DC"
                  radius={[0, 7, 7, 0]}
                  barSize={17}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </article>

        {/* Sector comparison */}
        <article className="chart-card glass">
          <div className="chart-heading">
            <div>
              <h3>Sector comparison</h3>
              <p>Average monthly predicted demand by sector</p>
            </div>
          </div>

          <div className="chart-container chart-small">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={sectorTotals}
                margin={{ top: 10, right: 10, left: 0, bottom: 35 }}
              >
                <CartesianGrid
                  stroke="#DCE8F2"
                  strokeDasharray="4 5"
                  vertical={false}
                />

                <XAxis
                  dataKey="sector"
                  interval={0}
                  angle={-16}
                  textAnchor="end"
                  tick={{ fill: "#7189A0", fontSize: 9 }}
                  axisLine={false}
                  tickLine={false}
                />

                <YAxis
                  tickFormatter={formatNumber}
                  tick={{ fill: "#8298AD", fontSize: 10 }}
                  axisLine={false}
                  tickLine={false}
                  width={45}
                />

                <Tooltip content={<CustomTooltip />} />

                <Bar
                  dataKey="average"
                  name="Average demand"
                  fill="#83B8D9"
                  radius={[7, 7, 0, 0]}
                  barSize={38}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </article>
      </div>

      <p className="chart-disclaimer">
        All values are synthetic model predictions, not verified job vacancies.
        Occupation and sector averages are calculated from the available
        forecast records.
      </p>
    </section>
  );
}
