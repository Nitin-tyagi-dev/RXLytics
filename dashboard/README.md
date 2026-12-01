  # Run RXLytics on Windows

Open PowerShell in the project root. Use the existing Python 3.13 installation to create a project-local environment.

```powershell
Set-Location 'C:\Users\Nitin Tyagi\Desktop\RXLytics'
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dashboard.txt
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py --server.address 127.0.0.1 --server.port 8501
```

If using the dependencies already installed for this demonstration, start directly.

```powershell
Set-Location 'C:\Users\Nitin Tyagi\Desktop\RXLytics'
$env:PYTHONPATH = (Resolve-Path .dashboard-deps).Path
python -m streamlit run dashboard/app.py --server.address 127.0.0.1 --server.port 8501
```

Open [RXLytics on localhost](http://127.0.0.1:8501). Press Ctrl+C in its terminal to stop it. The packaged US boundary file and local data exports support offline use after the dependencies are installed.

## Three-minute demonstration

1. **Market Overview.** Show the four national KPIs. Compare the claims and spending leaders, then hover the top-20% point on the concentration curve.
2. **Drug Intelligence.** Choose Eliquis / Apixaban. Compare its two national ranks. Switch the ranking metric, search the table for Semaglutide, and download the displayed results. Explain why the two unit-cost rankings use different 10,000-unit denominators.
3. **Prescriber and Geographic Intelligence.** Show the median beside the mean and explain the right-skewed distribution. Choose a Phase B drug, then change the map metric and inspect a state. Explain that the map follows prescriber locations and that the full table retains non-state codes.
4. **Therapeutic Class Analytics.** Switch from DPP-4 inhibitors to Statins. Compare claims and weighted expenditure per claim, then show ingredient shares and the verified name pairs.
5. **Data Quality and Methodology.** Compare the raw and cleaned file sizes. Open a phase validation panel and point out the age-specific reporting gaps and separate beneficiary-count coverage.

## Re-run validation

```powershell
.\.venv\Scripts\python.exe -m dashboard.validate
```
