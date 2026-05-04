run:
	docker-compose up --build

backend:
	cd backend && uvicorn app.main:app --reload

lint:
	@echo "Add ruff/black later"