Part 1: How to run LMIS tomorrow
You do not need to retrain the model, regenerate datasets, or run the Python pipeline tomorrow. Your generated CSV outputs and trained model files are already part of the project.

You only need to start two things:
1. FastAPI backend
2. React frontend
Step 1 — Prepare your laptop
Before leaving for college:
- Keep your LMIS project folder on your laptop.
- Make sure Python and Node.js are installed.
- Keep your laptop charger ready.
- Test the application once before the presentation.
- Have a backup copy of the project ZIP.
Step 2 — Start the backend
Open VS Code and open your main LMIS project folder.

Open a terminal and run:
py -m venv .venv


Only do this if you don't already have the virtual environment.

Activate it:
.\.venv\Scripts\Activate.ps1


Install dependencies only if they are not already installed:
pip install -r requirements.txt


Now start FastAPI from the main LMIS project folder, not from the backend folder:
py -m uvicorn backend.main:app --reload


You should see something similar to:
Uvicorn running on http://127.0.0.1:8000


Check these URLs in your browser:
- API health: http://127.0.0.1:8000/api/health
- API documentation: http://127.0.0.1:8000/docs
The health endpoint should return a healthy status.
Step 3 — Start the React frontend
Open a second terminal in VS Code.
cd frontend


If dependencies are already installed, just run:
npm run dev


If they are not installed:
npm install
npm run dev


You should see a local URL, usually:

http://localhost:5173

Open it in your browser.
Your final running setup
Terminal 1
FastAPI — Port 8000

Handles API requests and serves the existing analytical outputs.

Terminal 2
React + Vite — Port 5173

Displays your dashboard and communicates with FastAPI.

Important: Keep both terminals running throughout your presentation. Don't close them or press Ctrl+C.

If the browser shows a backend connection error, first check that Terminal 1 is still running. If the API returns an error, check that you started Uvicorn from the main project folder.
Part 2: Your technical implementation pitch
Since someone else will introduce the project and explain the problem statement, you should start directly with the technical architecture and implementation.

Here is a presentation script you can speak naturally. It should take approximately 3–4 minutes.



# LMIS — Technical Implementation and Demonstration

### 1. Technical architecture

Coming to the technical implementation, we have developed LMIS using a modular architecture consisting of a data-processing pipeline, a machine-learning layer, a FastAPI backend and a React-based frontend.

We have divided the implementation into four major stages.

The first stage is data processing. We have created a structured labour-market dataset containing historical demand records across five cities, four sectors and twelve occupations. We have also created job-description and training-course datasets for demonstrating the complete workflow.

The second stage is the intelligence layer, where we have implemented machine-learning and NLP techniques using Python.

For demand forecasting, we experimented with Linear Regression, Random Forest and XGBoost. We selected Random Forest based on its validation performance.

For skill intelligence, we implemented an NLP pipeline that processes job descriptions, identifies relevant skills and maps occupations against our predefined occupation taxonomy.

The third stage is training alignment. Here, we compare the extracted skills with the skills covered by training-course curricula. Based on this comparison, the system identifies potential gaps in training alignment across different cities and sectors.

The fourth stage is the recommendation layer. It combines demand forecasts and training-alignment results to classify occupation-city combinations into High, Medium and Monitor priorities.

### 2. Machine-learning implementation

For the forecasting model, we used features such as city, sector, occupation, historical demand, rolling averages and seasonal information.

We followed a chronological train-validation-test split to avoid randomly mixing historical and future records.

Our selected Random Forest model achieved a test MAE of approximately 8.04 and an R-squared value of 0.9772 on our synthetic test dataset.

We also compared it against a baseline model, where the MAE was approximately 9.24.

These results demonstrate the model's performance on our generated dataset, not its validated accuracy on real labour-market data.

### 3. Backend and frontend implementation

For the backend, we used FastAPI to expose REST APIs for dashboard analytics, forecasts, skill demand, training gaps and planning recommendations.

The React frontend consumes these APIs and presents the results through interactive charts, tables, filters and a geographic view.

We have also implemented global filters for city, sector and occupation, allowing users to explore the same analytical results from different perspectives.

### 4. Dashboard demonstration

Now I will demonstrate the implementation through our five modules.

- **Overview:** Provides the consolidated view of the labour-market analysis.
- **Demand Intelligence:** Displays historical demand signals and six-month forecasts.
- **Skills Intelligence:** Shows the skills extracted from job descriptions and their demand patterns.
- **Training Alignment:** Compares demanded skills against available course curricula and highlights potential coverage gaps.
- **Planning Insights:** Combines the outputs to generate priority signals for further investigation.

For example, if we select a particular city and occupation, we can explore its predicted demand, identify the skills associated with that occupation, examine whether the training courses cover those skills, and finally view the planning priority generated by the system.

This demonstrates how the different technical components work together rather than functioning as isolated modules.

### 5. Current implementation status

At present, we have implemented and tested the complete workflow using synthetic data.

This allowed us to demonstrate the forecasting, NLP, training-alignment and recommendation modules without claiming access to verified live labour-market information.

The next stage would be integrating authorised real-world data sources, validating model performance on actual observations and expanding the geographical and occupational coverage.

Our objective is to make LMIS a decision-support platform that helps planners identify potential skill-development priorities, while keeping final decisions with human authorities.