# 📗 Excel Dashboard — Setup Guide
## Banking Analytics & Risk Intelligence Platform

---

## Prerequisites
- Microsoft Excel 2019+ or Microsoft 365
- CSV data files from `/data/generate_data.py`

---

## Step 1: Import Data with Power Query

1. Open a **new Excel workbook**
2. Go to **Data → Get Data → From File → From CSV**
3. Import all 5 CSVs: `customers`, `accounts`, `transactions`, `loans`, `complaints`
4. In Power Query Editor, for each table:
   - Check data types (dates → Date, amounts → Decimal Number)
   - Click **Close & Load To → Only Create Connection**
5. Load all 5 as **connections** (not worksheets yet — we'll use them in PivotTables)

---

## Step 2: Create KPI Summary Sheet

### Sheet: `KPI_Dashboard`

**Create these Excel formulas** (reference the loaded tables):

| Cell | Label | Formula |
|------|-------|---------|
| B2 | Total Customers | `=COUNTA(customers[customer_id])` |
| B3 | Active Customers | `=COUNTIF(customers[is_active],"TRUE")` |
| B4 | Churn Rate | `=COUNTIF(customers[churn_flag],"TRUE")/B2` → format as % |
| B5 | Avg Credit Score | `=AVERAGE(customers[credit_score])` |
| B6 | Total Loan Book (£) | `=SUM(loans[principal_amount])` |
| B7 | Default Rate | `=COUNTIF(loans[default_flag],"TRUE")/COUNTA(loans[loan_id])` |
| B8 | Total Txn Volume (£) | `=SUMIF(transactions[amount],">"&0,transactions[amount])` |
| B9 | Fraud Alerts | `=COUNTIF(transactions[is_flagged],"TRUE")` |
| B10 | Neg. Complaint % | `=COUNTIF(complaints[sentiment_label],"NEGATIVE")/COUNTA(complaints[complaint_id])` |

**Format KPI cells:**
- Bold the labels (column A)
- Apply currency format to monetary values
- Use **Conditional Formatting** on B7 (Default Rate): Red if > 10%, Amber if > 5%, Green if ≤ 5%
- Apply icon sets (traffic lights) to Fraud Alerts and Churn Rate

---

## Step 3: PivotTable Sheets

### Sheet 1: `Credit_Risk_Pivot`

1. **Insert → PivotTable → Use this workbook's Data Model**
2. Configure:
   - Rows: `loans[loan_type]`
   - Values:
     - Count of `loan_id`
     - Sum of `principal_amount` (format £)
     - Average of `interest_rate` (format %)
     - Count of `default_flag` where TRUE (calculated field)
3. Add a **Calculated Field**: Default Rate = `default_count / loan_count`

**Add a PivotChart:**
- Select the PivotTable → Insert → Clustered Bar Chart
- Title: "Loan Default Rate by Type"
- Format bars: red for DEFAULTED, green for PAID_OFF

---

### Sheet 2: `Transaction_Analysis`

1. Insert PivotTable from Data Model
2. Configure:
   - Rows: `transactions[category]`
   - Columns: `transactions[transaction_type]`
   - Values: Sum of `amount`, Count of `transaction_id`
3. Add **Slicer** (PivotTable Analyze → Insert Slicer): `channel`, `is_flagged`

**Fraud Heatmap:**
- Separate PivotTable: Rows = `HOUR(transaction_date)`, Values = Count of `is_flagged`
- Select data → Insert → **Conditional Formatting → Color Scale** (white → red)

---

### Sheet 3: `Customer_Segments`

1. PivotTable: Rows = Credit Score Band (group manually: 300–579, 580–649, 650–699, 700–749, 750–850)
2. Values: Count of customers, Average income, Churn rate
3. Chart: **Radar/Spider chart** showing segment profiles

---

## Step 4: Charts to Build

### Chart 1: Monthly Transaction Trend (Line Chart)
```
Data range: PivotTable — month vs transaction volume
- Primary axis: Total Volume (£)
- Secondary axis: Fraud Count
- Chart type: Combo (Line + Bar)
```

### Chart 2: Loan Portfolio Composition (Donut Chart)
```
Data: loan_type | SUM(principal_amount)
Add data labels showing % of total
```

### Chart 3: Credit Score Distribution (Histogram)
```
Data: customers[credit_score]
- Insert → Statistics Chart → Histogram
- Set bin width to 50
- Add normal distribution overlay
```

### Chart 4: DTI vs Default Rate (Scatter Chart)
```
X axis: debt_to_income (individual loans)
Y axis: default_flag (0 or 1)
- Add trendline (polynomial or moving average)
- Format defaulted loans in red, good loans in blue
```

---

## Step 5: Dashboard Layout (`MAIN_DASHBOARD` sheet)

1. **Create a new sheet**: `MAIN_DASHBOARD`
2. **Hide gridlines**: View → uncheck Gridlines
3. **Background**: Set a light grey fill for the whole sheet (Format Cells)
4. **Layout sections** using shapes/borders:
   - Top banner: Company name + date (use `=TODAY()`)
   - Row 1: 4 KPI cards (Total Customers, Churn Rate, Default Rate, Fraud Alerts)
   - Row 2: Transaction trend line chart (left) + Loan donut chart (right)
   - Row 3: Credit risk bar chart (left) + Sentiment breakdown (right)

**Camera Tool (link charts to dashboard):**
- Insert → Camera tool (add to Quick Access Toolbar)
- Select chart in source sheet → Camera → paste into dashboard
- Now the dashboard auto-updates when data changes!

---

## Step 6: Dynamic Slicers & Timeline

1. Insert PivotTable anywhere (hidden sheet)
2. **PivotTable Analyze → Insert Slicer**:
   - City
   - Loan Type
   - Account Type
3. **Insert Timeline**: `transaction_date` / `submitted_date`
4. Move slicers to `MAIN_DASHBOARD` and connect to ALL PivotTables:
   - Right-click slicer → Report Connections → check all relevant PivotTables

---

## Step 7: Automation with VBA (Optional)

```vba
' Module: RefreshAll
' Refreshes all connections and PivotTables
Sub RefreshAllData()
    Dim conn As WorkbookConnection
    For Each conn In ThisWorkbook.Connections
        conn.Refresh
    Next conn
    
    Dim pt As PivotTable
    Dim ws As Worksheet
    For Each ws In ThisWorkbook.Worksheets
        For Each pt In ws.PivotTables
            pt.RefreshTable
        Next pt
    Next ws
    
    MsgBox "Dashboard refreshed: " & Now(), vbInformation
End Sub
```

**To add:**
1. `Alt + F11` → Insert → Module
2. Paste the code above
3. Insert → Shapes → Button on dashboard → Assign Macro → `RefreshAllData`

---

## Excel Formatting Standards

| Element | Format |
|---------|--------|
| Currency | `£#,##0.00` |
| Percentage | `0.00%` |
| Dates | `DD/MM/YYYY` |
| Large numbers | `#,##0` |
| Negative numbers | Red, brackets: `£#,##0.00;[Red](£#,##0.00)` |

---

## Pro Tips

- **Freeze panes**: View → Freeze Panes → Freeze Top Row on all data sheets
- **Named ranges**: Formulas → Name Manager — name your KPI ranges for easier referencing
- **Protect sheets**: Review → Protect Sheet on dashboard to prevent accidental edits
- **Save as .xlsm** if using VBA macros, otherwise .xlsx is fine
