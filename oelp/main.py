from fastapi import FastAPI, Request, UploadFile, File, Form, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse, Response

from .services import DataProcessor

# Initialize FastAPI app
app = FastAPI(
    title="Drug Concentration Analysis System",
    description="Modern sensor data analysis for drug concentration measurement",
    version="2.0.0"
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Initialize templates
templates = Jinja2Templates(directory="templates")

# Initialize data processor
processor = DataProcessor()

# Global variable to store current dataset (in production, use proper state management)
current_analysis = None


@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    """Main dashboard page."""
    return templates.TemplateResponse("dashboard.html", {"request": request})


@app.post("/upload")
async def upload_file(request: Request, file: UploadFile = File(...)):
    """
    Handle file upload and initial data processing.
    """
    global current_analysis
    
    try:
        # Validate file type
        if not file.filename.endswith(('.xlsx', '.xls')):
            return HTMLResponse(
                "<div class='alert alert-danger'>Please upload an Excel file (.xlsx or .xls)</div>",
                status_code=400
            )
        
        # Read file content
        content = await file.read()
        
        # Process data
        dataset = processor.read_excel_data(content, file.filename)
        
        # Perform analysis
        current_analysis = processor.analyze_complete_dataset(dataset)
        
        # Return simple success message with HTMX triggers
        return HTMLResponse(f"""
            <div class="text-success small">
                <i class="bi bi-check-circle me-1"></i>
                File uploaded: {file.filename}
            </div>
            <script>
                htmx.ajax('GET', '/data-preview', {{target: '#data-preview'}});
                htmx.ajax('GET', '/analysis-stats', {{target: '#analysis-stats'}});
                document.getElementById('export-btn').disabled = false;
            </script>
        """)
        
    except Exception as e:
        return HTMLResponse(
            f"<div class='text-danger small'><i class='bi bi-exclamation-triangle me-1'></i>Error: {str(e)}</div>",
            status_code=400
        )


@app.get("/data-preview")
async def get_data_preview(request: Request, page: int = 1, per_page: int = 20):
    """
    Return HTML table with data preview for HTMX with pagination.
    """
    if not current_analysis:
        return HTMLResponse("<div class='text-muted text-center py-3'>No data loaded. Please upload a file first.</div>")
    
    # Calculate pagination
    total_records = current_analysis.dataset.total_records
    start_idx = (page - 1) * per_page
    end_idx = min(start_idx + per_page, total_records)
    total_pages = (total_records + per_page - 1) // per_page
    
    # Get paginated data
    paginated_data = current_analysis.dataset.data[start_idx:end_idx]
    
    return templates.TemplateResponse("components/data_table.html", {
        "request": request,
        "data": paginated_data,
        "total_records": total_records,
        "current_page": page,
        "per_page": per_page,
        "total_pages": total_pages,
        "start_record": start_idx + 1,
        "end_record": end_idx
    })


@app.get("/analysis-stats")
async def get_analysis_stats(request: Request):
    """
    Return analysis statistics for HTMX.
    """
    if not current_analysis:
        return HTMLResponse("<div class='alert alert-warning'>No analysis available.</div>")
    
    return templates.TemplateResponse("components/stats_card.html", {
        "request": request,
        "slope": current_analysis.slope,
        "intercept": current_analysis.intercept,
        "r_squared": current_analysis.r_squared,
        "total_records": current_analysis.dataset.total_records
    })


@app.post("/calculate-concentration")
async def calculate_concentration_at_time(request: Request, time: float = Form(...)):
    """
    Calculate concentration at specific time point.
    """
    if not current_analysis:
        return HTMLResponse("<div class='alert alert-warning'>No data loaded. Please upload a file first.</div>")
    
    try:
        result = processor.get_concentration_at_time(current_analysis.dataset, time)
        
        return templates.TemplateResponse("components/concentration_result.html", {
            "request": request,
            "result": result
        })
        
    except Exception as e:
        return HTMLResponse(f"<div class='alert alert-danger'>Error: {str(e)}</div>")


@app.get("/chart-data")
async def get_chart_data():
    """
    Return chart data in JSON format for Plotly.
    """
    if not current_analysis:
        return JSONResponse({"error": "No data available"})
    
    # Prepare data for charts
    times = [data.time for data in current_analysis.dataset.data]
    currents = [data.current for data in current_analysis.dataset.data]
    voltages = [data.voltage for data in current_analysis.dataset.data]
    concentrations = [conc.concentration for conc in current_analysis.concentrations]
    
    # Create multiple traces for different visualizations
    chart_data = {
        "current_vs_time": {
            "x": times,
            "y": currents,
            "type": "scatter",
            "mode": "lines+markers",
            "name": "Current (mA)",
            "line": {"color": "#e74c3c", "width": 3}
        },
        "voltage_vs_time": {
            "x": times,
            "y": voltages,
            "type": "scatter",
            "mode": "lines+markers",
            "name": "Voltage (V)",
            "line": {"color": "#3498db", "width": 3}
        },
        "concentration_vs_time": {
            "x": times,
            "y": concentrations,
            "type": "scatter",
            "mode": "lines+markers",
            "name": "Concentration (M)",
            "line": {"color": "#2ecc71", "width": 3}
        }
    }
    
    return JSONResponse(chart_data)


@app.get("/export-csv")
async def export_csv():
    """
    Export analysis results as CSV file.
    """
    if not current_analysis:
        raise HTTPException(status_code=400, detail="No data to export")
    
    csv_content = processor.export_results_to_csv(current_analysis)
    
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=drug_concentration_analysis.csv"}
    )


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "version": "2.0.0"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
