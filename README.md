# Change Point Analysis and Statistical Modeling of Time Series Data

## Project Overview
This project analyzes Brent oil prices to detect structural changes and associate them with major geopolitical and economic events. The analysis uses Bayesian change point detection to identify when significant shifts occur in oil price dynamics.

## Business Objective
The main goal is to study how important events affect Brent oil prices, focusing on:
- Political decisions and conflicts in oil-producing regions
- Global economic sanctions
- OPEC policy changes
- Market reactions to geopolitical events

## Project Structure

```
├── data/
│   ├── raw/                    # Original Brent oil price data
│   ├── processed/              # Cleaned and processed data
│   └── events/                 # Major geopolitical events dataset
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   ├── 02_change_point_analysis.ipynb
│   ├── 03_bayesian_modeling.ipynb
│   └── 04_event_correlation.ipynb
├── src/
│   ├── data_processing.py      # Data cleaning and preprocessing
│   ├── change_point_models.py  # Bayesian change point models
│   ├── visualization.py        # Plotting and visualization functions
│   └── utils.py               # Utility functions
├── dashboard/
│   ├── app.py                 # Streamlit dashboard
│   └── components/            # Dashboard components
├── reports/
│   └── final_report.md        # Comprehensive analysis report
└── requirements.txt           # Python dependencies
```

## Key Learning Outcomes

### Skills
- Change Point Analysis & Interpretation
- Statistical Reasoning
- Using PyMC3 for Bayesian modeling
- Analytical Storytelling with Data

### Knowledge
- Probability distributions and model selection
- Bayesian inference
- Monte Carlo Markov Chain (MCMC)
- Model comparison
- Policy analysis

### Communication
- Reporting to government bodies
- Interactive dashboard for stakeholders

## Analysis Workflow

1. **Data Foundation**
   - Load and explore Brent oil price data
   - Research and compile major geopolitical events
   - Data cleaning and preprocessing

2. **Exploratory Analysis**
   - Time series properties analysis
   - Trend and stationarity testing
   - Visual exploration of price patterns

3. **Change Point Detection**
   - Bayesian change point modeling with PyMC3
   - Multiple change point detection
   - Model comparison and validation

4. **Event Correlation**
   - Match detected change points with known events
   - Statistical significance testing
   - Causal inference considerations

5. **Insights and Reporting**
   - Interactive dashboard development
   - Comprehensive report generation
   - Policy recommendations

## Assumptions and Limitations

### Assumptions
- Market efficiency: Prices reflect all available information
- Event impact: Major geopolitical events have measurable effects
- Time lag: Events may have delayed impacts on prices

### Limitations
- Correlation vs. Causation: Statistical correlation doesn't prove causation
- Market complexity: Many factors influence oil prices simultaneously
- Data quality: Historical event data may be incomplete or biased
- Model assumptions: Bayesian models make specific distributional assumptions

## Communication Strategy

### Primary Channels
1. **Interactive Dashboard**: Streamlit-based application for stakeholders
2. **Comprehensive Report**: Detailed analysis with policy recommendations
3. **Executive Summary**: High-level insights for decision-makers

### Target Audiences
- **Investors**: Risk management and investment strategies
- **Policymakers**: Economic stability and energy security
- **Energy Companies**: Operational planning and supply chain management

## Installation and Setup

```bash
# Clone the repository
git clone <repository-url>
cd change-point-analysis

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the dashboard
streamlit run dashboard/app.py
```

## Next Steps
1. Complete data collection and preprocessing
2. Implement Bayesian change point models
3. Develop interactive dashboard
4. Generate comprehensive analysis report 