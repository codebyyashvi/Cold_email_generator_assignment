"""FastAPI application for the Mini AI Cold Email System."""

from typing import Dict

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from csv_reader import read_csv_and_extract_leads
from models import CsvBatchResponse, GenerationRequest, GenerationResponse
from pipeline import run_pipeline
from prompts import system_thinking_summary

load_dotenv()

app = FastAPI(title="Mini AI Cold Email System")

app.add_middleware(
	CORSMiddleware,
	allow_origins=["*"],
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
)


@app.get("/health")
def health() -> Dict[str, str]:
	"""Health check endpoint."""
	return {"status": "ok"}


@app.post("/generate", response_model=GenerationResponse)
def generate_email(req: GenerationRequest) -> GenerationResponse:
	"""Generate cold email with subject lines, UAE version, and iterations.
	
	Args:
		req: GenerationRequest with product description, target audience, goal, region, and REQUIRED lead data
		
	Raises:
		HTTPException: If lead data is missing or insufficient
	
	Returns:
		GenerationResponse with complete email package
	"""
	if req.lead is None:
		raise ValueError("Lead data is REQUIRED for email generation. Please provide lead information from CSV.")
	
	normalized = run_pipeline(req)
	return GenerationResponse(
		original_email=normalized["original_email"],
		subject_lines=normalized["subject_lines"],
		uae_version=normalized["uae_version"],
		uae_change_explanations=normalized["uae_change_explanations"],
		uae_transformation=normalized["uae_transformation"],
		personalized_opening=normalized["personalized_opening"],
		failure_analysis=normalized["failure_analysis"],
		iteration_before=normalized["iteration_before"],
		iteration_after=normalized["iteration_after"],
		iteration_change_explanations=normalized["iteration_change_explanations"],
		system_thinking=system_thinking_summary(),
		pretty_output=normalized["pretty_output"],
		raw_model_output=normalized["raw_model_output"],
	)


@app.post("/generate-from-csv", response_model=CsvBatchResponse)
async def generate_from_csv(
	product_description: str = Form(...),
	target_audience: str = Form(...),
	goal: str = Form("Book a discovery call"),
	region: str = Form("UAE"),
	max_leads: int = Form(3),
	csv_file: UploadFile = File(...),
) -> CsvBatchResponse:
	"""Generate emails from CSV file with multiple leads."""
	csv_bytes = await csv_file.read()
	leads = await read_csv_and_extract_leads(csv_bytes, max_leads)

	results: list[GenerationResponse] = []
	for lead in leads:
		payload = GenerationRequest(
			product_description=product_description,
			target_audience=target_audience,
			goal=goal,
			region=region,
			lead=lead,
		)

		normalized = run_pipeline(payload)
		results.append(
			GenerationResponse(
				original_email=normalized["original_email"],
				subject_lines=normalized["subject_lines"],
				uae_version=normalized["uae_version"],
				uae_change_explanations=normalized["uae_change_explanations"],
				uae_transformation=normalized["uae_transformation"],
				personalized_opening=normalized["personalized_opening"],
				failure_analysis=normalized["failure_analysis"],
				iteration_before=normalized["iteration_before"],
				iteration_after=normalized["iteration_after"],
				iteration_change_explanations=normalized["iteration_change_explanations"],
				system_thinking=system_thinking_summary(),
				pretty_output=normalized["pretty_output"],
				raw_model_output=normalized["raw_model_output"],
			)
		)

	return CsvBatchResponse(processed_count=len(results), results=results)
