from fastapi import APIRouter

from app.api.v1 import (
    auth, users, diagnosis, sensors, anomalies, predictions,
    diseases, reports, consultations, dashboard, ab_testing,
    unknown_diseases, expert_profiles, spread_simulation, model_monitoring,
)

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/v1/auth", tags=["Authentication"])
api_router.include_router(users.router, prefix="/v1/users", tags=["Users"])
api_router.include_router(diagnosis.router, prefix="/v1/diagnosis", tags=["Diagnosis"])
api_router.include_router(sensors.router, prefix="/v1/sensors", tags=["Sensors"])
api_router.include_router(anomalies.router, prefix="/v1/anomalies", tags=["Anomalies"])
api_router.include_router(predictions.router, prefix="/v1/predictions", tags=["Predictions"])
api_router.include_router(diseases.router, prefix="/v1/diseases", tags=["Diseases"])
api_router.include_router(reports.router, prefix="/v1/reports", tags=["Reports"])
api_router.include_router(consultations.router, prefix="/v1/consultations", tags=["Consultations"])
api_router.include_router(dashboard.router, prefix="/v1/dashboard", tags=["Dashboard"])
api_router.include_router(ab_testing.router, prefix="/v1/ab-tests", tags=["A/B Testing"])
api_router.include_router(unknown_diseases.router, prefix="/v1/unknown-diseases", tags=["Unknown Diseases"])
api_router.include_router(expert_profiles.router, prefix="/v1/experts", tags=["Expert Profiles"])
api_router.include_router(spread_simulation.router, prefix="/v1/simulations", tags=["Spread Simulation"])
api_router.include_router(model_monitoring.router, prefix="/v1/monitoring", tags=["Model Monitoring"])
