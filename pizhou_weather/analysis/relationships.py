"""Trend fitting and relationships among meteorological variables."""
import pandas as pd
from scipy.stats import linregress, pearsonr, spearmanr, kendalltau
from .summaries import METRICS


def calculate_trends(annual):
    variables = METRICS
    trends = []
    for name in variables:
        result = linregress(annual.index.astype(float), annual[name])
        trends.append(dict(variable=name, n=len(annual), slope_per_year=result.slope,
                           intercept=result.intercept, r_squared=result.rvalue**2,
                           p_value=result.pvalue, standard_error=result.stderr))
    return pd.DataFrame(trends)


def calculate_correlations(monthly, anomaly):
    variables = METRICS
    correlations = []
    for label, source in [('monthly',monthly), ('monthly_anomaly',anomaly)]:
        for i, a in enumerate(variables):
            for b in variables[i+1:]:
                for method, function in [('pearson',pearsonr),('spearman',spearmanr),('kendall',kendalltau)]:
                    if source[a].nunique() < 2 or source[b].nunique() < 2:
                        r,p = float('nan'),float('nan')
                    else:
                        r,p = function(source[a],source[b])
                    correlations.append(dict(dataset=label, method=method, variable_a=a, variable_b=b,
                                             n=len(source), r=r, p_value=p))
    return pd.DataFrame(correlations)
