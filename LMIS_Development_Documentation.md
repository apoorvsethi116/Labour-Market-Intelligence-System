# LMIS — Labour Market Intelligence System
## Development Journey, Technical Decisions & Project Reference

**Document purpose:** Development reference and continuity document  
**Project stage:** Data engineering, ML, NLP and planning analytics completed; backend and frontend pending  
**Dataset status:** Synthetic prototype data

---

# 1. Project Overview

LMIS (Labour Market Intelligence System) is an AI-powered labour-market analytics and planning platform designed to help government skill-development planners understand the relationship between employer demand and training provision.

The system aims to identify:

- Which occupations and skills employers demand.
- How demand varies across cities and sectors.
- How demand may change over the coming months.
- Whether existing training courses cover demanded skills.
- Where occupation-specific training alignment may be insufficient.
- Which occupations and locations deserve further planning attention.

### Intended users

- Ministry of Skill Development and Entrepreneurship (MSDE)
- State Skill Development Departments
- District Skill Development Committees
- Sector Skill Councils
- Training institutions and workforce planners

**Project positioning:** LMIS is a labour-market intelligence and planning system, not a job portal or recruitment platform. It is intended to complement existing employment and skill-development systems by providing analytical insights.

---

# 2. Initial Development Strategy

We decided to build the project in stages rather than immediately developing the frontend.

The strategy was:

1. Establish a structured dataset.
2. Understand and validate the data.
3. Build and evaluate demand forecasting models.
4. Generate future demand estimates.
5. Extract skills from job descriptions using NLP.
6. Compare employer skill demand with training-course coverage.
7. Generate planning recommendations.
8. Develop APIs and connect the analytics to a React dashboard.

### Why this approach?

The dashboard should display actual analytical outputs, not static sample charts. Therefore, we first built the analytical engine independently and planned the user interface around its capabilities.

All development was performed using Python and VS Code.

---

# 3. Dataset Strategy and Structure

Initially, we did not have a verified, integrated dataset containing all the required employer-demand and training information.

Instead of delaying development, we decided to use synthetic data to build a working prototype.

### Main historical dataset

| Parameter | Value |
|---|---:|
| Total records | 1,440 |
| Cities | 5 |
| Sectors | 4 |
| Occupations | 12 |
| Historical period | 24 months |
| Period covered | 2024–2025 |
| Columns | 30 |
| Records with forecast target | 1,380 |

### Cities

Indore, Jabalpur, Pune, Bengaluru and Hyderabad.

### Sectors

- Information Technology
- Automotive and EV
- Construction
- Renewable Energy

### Master occupation taxonomy

We established the original historical dataset's 12 occupations as the master taxonomy.

This decision was important because the initial NLP dataset contained different occupation names, such as Backend Developer, Civil Engineer and Machine Learning Engineer.

We aligned job postings and training courses with the original 12 occupations instead of changing the forecasting dataset.

**Reason:** Forecasting, NLP and training analysis must use consistent occupation and sector definitions. Otherwise, their outputs cannot be reliably combined.

### Synthetic supporting datasets

We created:

- Synthetic job descriptions: 36 postings, three per occupation.
- Synthetic training courses: 12 courses, one per occupation.
- Occupation taxonomy: 12 occupations with associated sectors and skills.

All records are explicitly marked as synthetic.

---

# 4. Data Inspection and Preparation

We first performed exploratory data analysis to understand:

- Dataset dimensions and structure.
- Missing values.
- City-wise distribution.
- Sector-wise distribution.
- Occupation distribution.
- Numerical feature distributions.

The initial dataset contained 1,440 records.

For forecasting, the 60 records without a future target were excluded, leaving 1,380 labelled records.

### Features selected for forecasting

We selected:

**Categorical features**
- City
- Sector
- Occupation

**Time-related features**
- Year
- Month
- Month sine
- Month cosine

**Demand-related features**
- Current job-posting demand proxy
- Three-month rolling demand average
- Six-month rolling demand average

**Target:** Next month's demand.

### Why these features?

- City, sector and occupation identify the labour-market segment.
- Month and year represent temporal information.
- Rolling averages capture recent demand patterns.
- Cyclical month features represent seasonal patterns.

The target was next-month demand, not an actual confirmed future vacancy count.

---

# 5. Demand Forecasting: Model Selection Journey

We experimented with three machine-learning models.

### Initial Random Forest model

The first model was a Random Forest Regressor.

Initial configuration:

- 200 estimators
- Maximum depth: 10
- Minimum samples per leaf: 2
- Random state: 42

The initial chronological split used:

- Training: Records up to December 2024.
- Testing: Records from January 2025 onward.

| Metric | Result |
|---|---:|
| MAE | 8.04 |
| RMSE | 13.45 |
| R² | 0.9772 |
| Baseline MAE | 9.24 |

The Random Forest model performed better than the baseline.

### Model comparison

We then compared three algorithms using the same initial train-test split.

| Model | MAE | RMSE | R² |
|---|---:|---:|---:|
| Linear Regression | 7.8972 | 12.5336 | 0.9802 |
| Random Forest | 8.0422 | 13.4498 | 0.9772 |
| XGBoost | 7.7571 | 13.3898 | 0.9774 |

**Initial observation:**

- XGBoost achieved the lowest MAE.
- Linear Regression achieved the lowest RMSE and highest R².
- Random Forest was competitive.

We did not select the final model using these test results alone.

### Improved model-selection strategy

We introduced a separate chronological validation period.

| Dataset | Time period | Records |
|---|---|---:|
| Training | Up to August 2024 | 480 |
| Validation | September–December 2024 | 240 |
| Final testing | January 2025 onward | 660 |

Models were compared using validation MAE.

| Model | Validation MAE |
|---|---:|
| Random Forest | 8.8602 |
| XGBoost | 9.0462 |
| Linear Regression | 33.8993 |

### Final model decision: Random Forest

We selected Random Forest because it achieved the lowest validation MAE.

After selection, the model was retrained using the combined training and validation data, then evaluated on the untouched final test set.

**Final evaluation:**

| Metric | Result |
|---|---:|
| MAE | 8.0422 |
| RMSE | 13.4498 |
| R² | 0.9772 |
| Baseline MAE | 9.2364 |

The selected model improved MAE by approximately 12.9% compared with the baseline.

### Why Random Forest?

The final decision was based on:

1. Validation MAE.
2. Chronological validation.
3. Comparison against other models.
4. Final test performance.
5. Performance relative to a baseline.

This is a better model-selection strategy than simply choosing the model with the lowest initial test error.

**Important:** These results measure performance on synthetic data. They do not demonstrate real-world forecasting accuracy.

---

# 6. Model Interpretation and Error Analysis

We generated visualizations to understand model behaviour.

These included:

- Actual versus predicted demand.
- Prediction error distribution.
- Feature importance.
- City-wise prediction analysis.
- Occupation-level demand trends.

### Feature importance observations

The most influential features were:

| Feature | Approximate importance |
|---|---:|
| Current demand proxy | 0.3739 |
| Three-month rolling average | 0.3065 |
| Six-month rolling average | 0.3063 |

Other features had much smaller individual importance.

### Interpretation

The model relies heavily on recent demand and historical demand trends.

This makes sense for the smooth synthetic demand patterns used in the prototype.

However, feature importance does not establish causation. It also does not prove that the model will perform similarly on real labour-market data.

---

# 7. Six-Month Demand Forecasting

After evaluating the model, we developed a forecasting process to generate six future monthly estimates.

The final forecasting process:

1. Trains a Random Forest model on all 1,380 labelled historical records.
2. Groups data by city, sector and occupation.
3. Predicts the next month.
4. Adds that prediction to the demand history.
5. Recalculates rolling averages.
6. Predicts the following month.
7. Repeats the process for six months.

This is called recursive forecasting.

### Output

- 5 cities
- 12 occupations
- 6 future months
- 360 forecast records

Example: Indore — IT — Software Developer.

| Forecast month | Predicted demand |
|---|---:|
| January 2026 | 191.71 |
| February 2026 | 194.87 |
| March 2026 | 197.92 |
| April 2026 | 196.45 |
| May 2026 | 190.60 |
| June 2026 | 173.31 |

### Decision and limitation

We used recursive forecasting to generate a complete six-month planning horizon.

However, recursive predictions can accumulate errors because earlier predictions become inputs for later predictions.

The forecasts must therefore be treated as synthetic scenario estimates, not confirmed vacancies.

---

# 8. NLP Pipeline: Extracting Skills from Job Descriptions

The next objective was to extract employer-demanded skills from job descriptions.

We created a synthetic job-description dataset with 36 postings aligned to the master occupation taxonomy.

### NLP approach

The pipeline uses:

- A skill dictionary.
- Text preprocessing.
- TF-IDF occupation profiles.
- Cosine similarity.
- Exact occupation-title matching.
- TF-IDF fallback for unfamiliar titles.

### Occupation-mapping decision

We implemented exact title matching first because the synthetic postings already use the master occupation taxonomy.

TF-IDF similarity is used as a fallback for unknown titles.

Mappings with similarity below 0.10 are treated as unmapped.

The sector is assigned from the master occupation taxonomy after mapping.

### NLP results

| Parameter | Result |
|---|---:|
| Job postings | 36 |
| Extracted skill records | 219 |
| Successfully mapped postings | 36 |
| Unmapped postings | 0 |
| Occupations | 12 |

Each occupation had three synthetic job postings.

### Top extracted skills

- Electrical wiring: 15
- Maintenance: 15
- Python: 9
- Testing: 9
- Construction safety: 6
- Battery management systems: 6
- Photovoltaic systems: 6
- Electrical systems: 6
- SQL: 6
- Vehicle maintenance: 6

### Decision and improvement identified

We identified that generic terms such as maintenance and testing can appear frequently in the extracted results.

We decided that the next NLP refinement should distinguish:

- Specific technical skills.
- Generic competencies.
- Other non-technical skills.

This will prevent generic terms from being interpreted as strong evidence of a technical training gap.

### NLP outputs

The pipeline generates:

- Processed job postings.
- Extracted skill records.
- Overall skill demand.
- City-wise skill demand.
- Sector-wise skill demand.
- Occupation-wise skill demand.
- Monthly skill demand.

---

# 9. Training Supply Dataset

We created a synthetic training-course dataset containing 12 courses, one aligned with each master occupation.

Each course includes:

- Course ID and name.
- City.
- Sector.
- Occupation.
- Covered skills.
- Available seats.
- Enrolled students.
- Completed students.

The purpose was to create a basic representation of training provision that could be compared with employer skill demand.

**Important distinction:** Course curriculum coverage is not the same as the number of qualified workers available in the labour market.

Course seats, enrolments and completions are also not equivalent to currently available qualified workforce supply.

---

# 10. Skill-Gap Analysis

This stage compares skills extracted from employer job descriptions with skills covered by training courses.

The initial implementation checked local city-sector coverage and wider sector coverage.

We then identified that occupation alignment also needed to be measured.

### Final four-level coverage classification

We introduced four coverage categories.

| Coverage level | Logic |
|---|---|
| Exact occupation coverage | Same city, sector, occupation and skill |
| Local sector coverage | Same city, sector and skill, potentially a different occupation |
| Sector coverage outside city | Same sector and skill in another city |
| No sector course coverage | No matching course in the sector |

This was an important design improvement.

A course that teaches a skill for a different occupation should not automatically be treated as exact occupation-specific training.

### Latest skill-gap results

Total demanded skill combinations: 219.

| Coverage status | Combinations |
|---|---:|
| Exact occupation coverage | 37 |
| Local sector coverage | 15 |
| Sector coverage outside city | 152 |
| No sector course coverage | 15 |

### City-wise findings

- Bengaluru: 12 exact occupation coverage combinations.
- Hyderabad: 10.
- Indore: 15.
- Jabalpur: 0.
- Pune: 0.

These figures are generated from the synthetic course allocation.

### Sector-wise findings

- Automotive & EV: 6 combinations without sector course coverage.
- Construction: 3.
- IT: 0.
- Renewable Energy: 6.

### Decision

We retained two separate concepts:

1. Whether a course covers a skill in the same city and sector.
2. Whether that course is specifically aligned with the demanded occupation.

This makes the planning analysis more meaningful than a simple yes/no comparison.

### Generated reports

- `skill_gap_analysis.csv`
- `potential_training_gaps.csv`
- `occupation_alignment_gaps.csv`
- `city_skill_gap_summary.csv`
- `sector_skill_gap_summary.csv`

---

# 11. Planning Recommendation Engine

The recommendation engine combines:

- Six-month demand forecasts.
- Demand trends.
- Relative demand levels.
- Occupation-specific course alignment.
- Local sector coverage.
- Outside-city sector coverage.
- Skills without sector-level course coverage.

### Demand trend calculation

The system compares the first and last months of the six-month forecast.

- Increase above 5%: INCREASING.
- Decrease below -5%: DECREASING.
- Between those thresholds: STABLE.

### Relative demand classification

We use the 75th percentile of average forecast demand across the 60 city-sector-occupation combinations.

The resulting threshold is:

**127.62**

Combinations at or above this threshold are classified as HIGHER RELATIVE DEMAND.

This is a relative ranking within our synthetic dataset, not an official labour-market shortage threshold.

### Planning priority logic

We introduced a rule-based priority system.

| Priority | General logic |
|---|---|
| HIGH | Higher relative demand combined with sector gaps or occupation-alignment gaps |
| MEDIUM | Sector gaps or occupation-alignment gaps without the combined high-demand condition |
| MONITOR | No qualifying gap condition |

The recommendations are intended to guide further investigation, not automatically determine government policy.

### Latest recommendation-engine results

| Metric | Result |
|---|---:|
| Occupation-city combinations | 60 |
| Increasing demand | 12 |
| Stable demand | 38 |
| Decreasing demand | 10 |
| HIGH priority | 6 |
| MEDIUM priority | 26 |
| MONITOR | 28 |

### Examples of higher-priority combinations

- Hyderabad — Software Developer.
- Bengaluru — Data Analyst.
- Hyderabad — Electrician.
- Pune — Automotive Technician.
- Pune — Electrician.
- Bengaluru — Cloud Support Associate.

The Hyderabad Software Developer combination had an average synthetic forecast demand of approximately 419.04.

### Important terminology clarification

The current recommendation report uses `occupation_alignment_gap_skills` to count skills without exact occupation coverage in the same city.

It should be understood as a **local occupation-alignment gap**, not proof that no matching occupation-specific course exists anywhere.

A future refinement should explicitly distinguish local occupation alignment from occupation-aligned training available in other cities.

### Generated recommendation reports

- `lmis_recommendations.csv`
- `lmis_city_planning_summary.csv`
- `lmis_sector_planning_summary.csv`
- `lmis_forecast_summary.csv`

---

# 12. Overall Technical Decisions and Their Reasons

| Decision | Reason |
|---|---|
| Use synthetic data initially | Build a complete working prototype without waiting for external data access |
| Establish one master occupation taxonomy | Keep forecasting, NLP and training data aligned |
| Use chronological validation | Respect time order and reduce evaluation leakage |
| Compare three models | Avoid choosing a model based on assumptions |
| Select Random Forest using validation MAE | It performed best on the validation period |
| Retrain after model selection | Use training and validation data before final evaluation |
| Use recursive forecasting | Produce a six-month forecast horizon |
| Use exact title matching before TF-IDF | Improve mapping reliability for known occupation names |
| Use cosine similarity as fallback | Support unfamiliar occupation titles |
| Compare demand against course curricula | Identify potential training coverage gaps |
| Introduce four coverage levels | Distinguish exact occupation alignment from general sector coverage |
| Use rule-based recommendations | Make planning logic transparent and explainable |
| Use relative demand thresholds | Prioritize combinations within the prototype dataset without inventing official shortage thresholds |
| Keep provenance fields | Clearly identify synthetic outputs |

---

# 13. Current Project Architecture

The analytical system currently has five major components:

1. **Data Layer:** Historical demand, job descriptions, training courses and occupation taxonomy.
2. **Forecasting Layer:** Random Forest demand prediction and six-month recursive forecasting.
3. **NLP Layer:** Skill extraction and occupation mapping.
4. **Skill-Gap Layer:** Comparison between employer skill demand and training curriculum coverage.
5. **Recommendation Layer:** Rule-based planning priorities and city/sector summaries.

The outputs are currently stored as CSV reports, while trained models are stored as serialized model files.

---

# 14. Current Limitations and Risks

The following limitations must remain visible during future development.

### Synthetic data

All current model results, job postings, course details, demand estimates and planning recommendations are synthetic.

They must not be presented as actual employment statistics.

### Forecasting reliability

The high R² and low MAE are results from a controlled synthetic dataset. Real-world performance must be evaluated using appropriate real data.

### Training supply representation

Course coverage does not prove that trained workers are available, qualified, unemployed or willing to work in a particular location.

### NLP extraction

Generic skills such as maintenance and testing require better classification.

### Occupation alignment

Exact occupation coverage, local sector coverage and wider sector availability must remain separate measures.

### External data integration

For a real deployment, sources such as PLFS, NCS, e-Shram, NCO, NSDC and PMKVY must be evaluated for access, licensing, update frequency and data granularity.

No assumption should be made that all government data is freely available through unrestricted APIs or bulk downloads.

---

# 15. Development Roadmap from This Point

The analytical prototype is established. The next phase is application development.

### Phase A — Analytics refinement

1. Separate generic and technical skills.
2. Refine occupation-alignment gap terminology.
3. Verify consistency between recommendation and skill-gap reports.
4. Add clear provenance and confidence indicators.

### Phase B — FastAPI backend

Build APIs to expose:

- Dashboard overview.
- Demand forecasts.
- City-wise analytics.
- Sector-wise analytics.
- Occupation-wise analytics.
- Skill demand.
- Training coverage.
- Planning recommendations.

The backend should read the existing analytical outputs and provide structured responses to the frontend.

### Phase C — React dashboard

Develop a government-facing dashboard with:

- Overview KPIs.
- City and sector filters.
- Demand forecast charts.
- Occupation comparisons.
- Skill demand analysis.
- Training coverage visualizations.
- Planning priority tables.
- Interactive geographical insights.

### Phase D — Integration and testing

- Connect React with FastAPI.
- Test all API responses.
- Verify filtering and chart calculations.
- Handle missing data and errors.
- Clearly label synthetic information.
- Test the complete application.

### Phase E — Real-data readiness

- Identify suitable official data sources.
- Establish data provenance.
- Normalize occupation and sector taxonomies.
- Evaluate data quality.
- Retrain and re-evaluate models using real data.
- Compare real-data model performance with the synthetic prototype.

---

# 16. Final Development Principle

LMIS should remain an explainable, evidence-informed labour-market intelligence platform.

Its purpose is not simply to predict numbers. It should connect three important dimensions:

**Employer Demand → Skill Requirements → Training Provision**

The forecasting model estimates possible demand trends. NLP identifies the skills appearing in employer descriptions. Skill-gap analysis compares those skills with training curricula. The recommendation engine translates these signals into planning questions and priorities.

The system should help government planners understand where further investigation, training alignment or capacity review may be required.

**Current milestone:** Synthetic data pipeline, forecasting, NLP, skill-gap analysis and recommendation engine completed.

**Next milestone:** FastAPI backend development, followed by the React dashboard.

**Reference rule:** Do not change the core project direction into a job portal or recruitment application. Continue developing LMIS as a government-oriented labour-market intelligence and skill-development planning system.