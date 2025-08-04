launch_api:
	uvicorn recommendation_app.application.app:app --host 0.0.0.0 --port 8081 --workers ${API_WORKERS} --loop asyncio --log-level warning
