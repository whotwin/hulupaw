# My Custom Skill

## Description

This skill provides data analysis capabilities for structured text data.
It can parse CSV/TSV content, compute summary statistics, and generate
Markdown-formatted reports.

## Triggers

This skill activates when the user asks to:
- Analyze tabular text data
- Compute statistics on CSV/TSV data
- "summarize the data"
- "analyze these numbers"
- "create a data report"

## Instructions

When this skill is activated, assist the user by following these steps:

### 1. Parse Input Data
- Detect whether the input is CSV, TSV, or pipe-delimited.
- If no delimiter can be detected, ask the user to clarify the format.
- Parse the header row to identify column names.

### 2. Compute Summary Statistics
For each numeric column:
  - Count: number of non-empty values
  - Sum, Mean, Min, Max
  - If there are missing values, report the count

For each text/categorical column:
  - Count of unique values
  - Top 3 most frequent values with their counts

### 3. Generate Report
Format results as a Markdown table:

```
## Data Summary

**Input**: <description>
**Rows**: N, **Columns**: M

### Numeric Columns

| Column | Count | Min | Max | Mean | Sum | Missing |
|--------|-------|-----|-----|------|-----|---------|
| ...    | ...   | ... | ... | ...  | ... | ...     |

### Categorical Columns

| Column | Unique | Top Values |
|--------|--------|------------|
| ...    | ...    | ...        |
```

### 4. Offer Next Steps
After presenting the summary, suggest:
- Data visualization (if appropriate tools are available)
- Export to file
- Deeper analysis on specific columns

## Supported Data Formats

- CSV (comma-separated): `a,b,c\n1,2,3`
- TSV (tab-separated): `a\tb\tc\n1\t2\t3`
- Pipe-delimited: `a|b|c\n1|2|3`

## Example

User input:
```
Name,Age,Score
Alice,30,95
Bob,25,87
Charlie,35,92
Diana,28,91
```

Expected response: A Markdown summary table with statistics for Age and Score,
plus a categorical summary for Name.
