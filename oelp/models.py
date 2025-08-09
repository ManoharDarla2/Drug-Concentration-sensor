from typing import List, Optional
from pydantic import BaseModel, Field


class SensorData(BaseModel):
    """Model for individual sensor reading."""
    time: float = Field(..., description="Time in seconds")
    current: float = Field(..., description="Current in mA")
    voltage: float = Field(..., description="Voltage in V")


class DataSet(BaseModel):
    """Model for complete dataset."""
    data: List[SensorData]
    filename: Optional[str] = None
    total_records: int = Field(default=0)


class ConcentrationRequest(BaseModel):
    """Model for concentration calculation request."""
    time: float = Field(..., description="Time point for concentration calculation")


class ConcentrationResponse(BaseModel):
    """Model for concentration calculation response."""
    time: float
    current: float
    voltage: float
    concentration: float = Field(..., description="Calculated concentration in M")


class AnalysisResult(BaseModel):
    """Model for complete analysis results."""
    dataset: DataSet
    slope: float = Field(..., description="Linear regression slope")
    intercept: float = Field(..., description="Linear regression intercept")
    r_squared: float = Field(..., description="Correlation coefficient")
    concentrations: List[ConcentrationResponse]


class UploadResponse(BaseModel):
    """Model for file upload response."""
    success: bool
    message: str
    data_preview: Optional[List[SensorData]] = None
    total_records: Optional[int] = None
