"""Gemini Pro reasoning engine for medical explanations."""

import json
from typing import Any, Dict, List, Optional

try:
    import google.generativeai as genai
except ImportError:
    raise ImportError(
        "google-generativeai not installed. Run: pip install google-generativeai"
    )

from ..config import GoogleAIConfig
from ..utils import logger


class GeminiReasoner:
    """Gemini Pro powered medical reasoning engine."""

    def __init__(self, config: Optional[GoogleAIConfig] = None):
        """
        Initialize Gemini reasoner.

        Args:
            config: Google AI configuration
        """
        if config is None:
            from ..config import get_config

            config = get_config().google_ai

        self.config = config

        # Configure Gemini
        if not config.api_key:
            raise ValueError(
                "GOOGLE_AI_API_KEY not set. Please configure in .env file"
            )

        genai.configure(api_key=config.api_key)

        # Initialize model
        self.model = genai.GenerativeModel(
            model_name=config.model_name,
            generation_config={
                "temperature": config.temperature,
                "max_output_tokens": config.max_output_tokens,
            },
        )

        logger.info(f"Initialized Gemini model: {config.model_name}")

    def generate_medical_report(
        self,
        patient_metadata: Dict[str, Any],
        similar_cases: List[Dict[str, Any]],
        disease_distribution: Dict[str, int],
        average_similarity: float,
    ) -> Dict[str, Any]:
        """
        Generate medical diagnostic report using Gemini.

        Args:
            patient_metadata: Patient demographics (age, gender, eye)
            similar_cases: List of top-K similar cases
            disease_distribution: Disease label counts
            average_similarity: Average similarity score

        Returns:
            Medical report with diagnosis, confidence, and reasoning
        """
        logger.info("Generating medical report with Gemini Pro...")

        # Build prompt
        prompt = self._build_medical_prompt(
            patient_metadata, similar_cases, disease_distribution, average_similarity
        )

        # Generate response
        try:
            response = self.model.generate_content(prompt)
            report_text = response.text

            # Parse structured output (try to extract JSON if present)
            try:
                # Look for JSON in response
                if "{" in report_text and "}" in report_text:
                    json_start = report_text.index("{")
                    json_end = report_text.rindex("}") + 1
                    json_str = report_text[json_start:json_end]
                    structured_report = json.loads(json_str)
                else:
                    # Fallback: create structure from text
                    structured_report = self._parse_text_report(report_text)
            except Exception as e:
                logger.warning(f"Failed to parse JSON from response: {e}")
                structured_report = self._parse_text_report(report_text)

            # Add metadata
            structured_report["num_similar_cases"] = len(similar_cases)
            structured_report["average_similarity"] = average_similarity
            structured_report["raw_text"] = report_text

            logger.info("Medical report generated successfully")
            return structured_report

        except Exception as e:
            logger.error(f"Gemini generation failed: {e}")
            return {
                "error": str(e),
                "diagnosis": "Unable to generate diagnosis",
                "confidence": 0.0,
            }

    def _build_medical_prompt(
        self,
        patient_metadata: Dict[str, Any],
        similar_cases: List[Dict[str, Any]],
        disease_distribution: Dict[str, int],
        average_similarity: float,
    ) -> str:
        """Build prompt for Gemini."""
        # Format patient info
        patient_info = f"""
Patient Information:
- Age: {patient_metadata.get('age', 'Unknown')}
- Gender: {patient_metadata.get('gender', 'Unknown')}
- Eye: {patient_metadata.get('eye', 'Unknown')}
"""

        # Format similar cases
        cases_info = "\nTop Similar Cases:\n"
        for idx, case in enumerate(similar_cases[:10], 1):
            payload = case["payload"]
            score = case["score"]
            diseases = ", ".join(payload.get("diseases", ["Unknown"]))
            age = payload.get("age", "N/A")
            gender = payload.get("gender", "N/A")

            cases_info += f"{idx}. Patient (Age: {age}, Gender: {gender}) - Similarity: {score:.2f}\n"
            cases_info += f"   Diagnoses: {diseases}\n"

        # Format disease distribution
        disease_info = "\nDisease Distribution in Similar Cases:\n"
        total_cases = len(similar_cases)
        for disease, count in sorted(
            disease_distribution.items(), key=lambda x: x[1], reverse=True
        ):
            percentage = (count / total_cases) * 100
            disease_info += f"- {disease}: {count}/{total_cases} ({percentage:.1f}%)\n"

        # Build full prompt
        prompt = f"""You are an expert ophthalmologist analyzing fundus photographs for disease diagnosis.

{patient_info}
{cases_info}
{disease_info}

Average Similarity Score: {average_similarity:.2f}

Based on these similar historical cases, provide a comprehensive medical assessment.

**Instructions:**
1. Identify the most likely primary diagnosis based on case similarity and disease prevalence
2. Calculate confidence percentage based on:
   - Disease prevalence in similar cases
   - Average similarity score (higher = more confident)
   - Consistency across cases
3. Provide evidence-based reasoning citing similar cases
4. Suggest recommended follow-up actions
5. Note any risk factors or comorbidities

**Output Format (JSON):**
{{
  "primary_diagnosis": "Disease name",
  "confidence_percentage": 85,
  "supporting_diagnoses": ["Other possible conditions"],
  "reasoning": "Detailed explanation citing similar cases",
  "evidence": [
    "7 out of 10 similar cases show diabetic retinopathy",
    "High similarity scores (avg 0.87) increase confidence"
  ],
  "follow_up_recommendations": [
    "Comprehensive dilated eye exam",
    "Blood glucose monitoring"
  ],
  "risk_factors": ["Age over 60", "Diabetes"],
  "severity": "Moderate"
}}

**Important:**
- Be conservative with confidence scores
- If cases show mixed diagnoses, report uncertainty
- Always recommend professional medical consultation
- Base reasoning strictly on provided similar cases
"""

        return prompt

    def _parse_text_report(self, text: str) -> Dict[str, Any]:
        """Parse text report into structured format (fallback)."""
        # Simple extraction logic
        lines = text.strip().split("\n")

        report = {
            "primary_diagnosis": "Unknown",
            "confidence_percentage": 50,
            "reasoning": text,
            "evidence": [],
            "follow_up_recommendations": [],
        }

        # Try to extract diagnosis from first lines
        for line in lines[:5]:
            if "diagnosis" in line.lower():
                parts = line.split(":", 1)
                if len(parts) == 2:
                    report["primary_diagnosis"] = parts[1].strip()
                    break

        return report
