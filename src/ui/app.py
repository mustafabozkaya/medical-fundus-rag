"""Gradio UI for Medical Fundus RAG System."""

from pathlib import Path
from typing import Optional, Tuple

import gradio as gr
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from ..config import get_config
from ..embeddings.biomedclip_embedder import BiomedCLIPEmbedder
from ..explainability.confidence_calculator import ConfidenceCalculator
from ..explainability.gemini_reasoner import GeminiReasoner
from ..explainability.retrieval_engine import RetrievalEngine
from ..utils import logger


class MedicalRAGInterface:
    """Gradio interface for medical fundus diagnosis."""

    def __init__(self):
        """Initialize the interface."""
        logger.info("Initializing Medical RAG Interface...")

        # Initialize components
        self.embedder = BiomedCLIPEmbedder()
        self.retrieval_engine = RetrievalEngine(embedder=self.embedder)
        self.reasoner = GeminiReasoner()
        self.confidence_calc = ConfidenceCalculator()

        self.config = get_config()

        logger.info("Medical RAG Interface initialized successfully")

    def analyze_fundus_image(
        self,
        image: np.ndarray,
        age: Optional[int],
        gender: Optional[str],
        eye: Optional[str],
        top_k: int = 10,
    ) -> Tuple[str, str, object]:
        """
        Analyze a fundus image and generate diagnosis.

        Args:
            image: Input fundus image (numpy array)
            age: Patient age
            gender: Patient gender
            eye: Left or Right eye
            top_k: Number of similar cases

        Returns:
            Tuple of (medical_report, confidence_explanation, disease_chart)
        """
        logger.info("Analyzing fundus image...")

        # Save temporary image
        temp_path = Path("temp_fundus.jpg")
        Image.fromarray(image.astype(np.uint8)).save(temp_path)

        try:
            # Build age filter
            age_range = None
            if age:
                age_range = (max(0, age - 10), age + 10)

            # Retrieve similar cases
            similar_cases = self.retrieval_engine.retrieve_similar_cases(
                query_image_path=str(temp_path),
                top_k=top_k,
                age_range=age_range,
                gender=gender,
            )

            if not similar_cases:
                return (
                    "No similar cases found. Please check database connection.",
                    "",
                    None,
                )

            # Get disease distribution
            disease_dist = self.retrieval_engine.get_disease_distribution(similar_cases)
            avg_similarity = self.retrieval_engine.get_average_similarity(similar_cases)

            # Generate medical report with Gemini
            patient_metadata = {"age": age, "gender": gender, "eye": eye}

            medical_report = self.reasoner.generate_medical_report(
                patient_metadata=patient_metadata,
                similar_cases=similar_cases,
                disease_distribution=disease_dist,
                average_similarity=avg_similarity,
            )

            # Calculate confidence
            primary_diagnosis = medical_report.get("primary_diagnosis", "Unknown")
            confidence_info = self.confidence_calc.get_confidence_explanation(
                similar_cases, primary_diagnosis
            )

            # Format output
            report_text = self._format_medical_report(medical_report, confidence_info)

            # Create disease distribution chart
            chart = self._create_disease_chart(disease_dist)

            # Similar cases gallery
            similar_images = self._get_similar_images(similar_cases[:6])

            return report_text, similar_images, chart

        except Exception as e:
            logger.error(f"Analysis failed: {e}")
            return f"Error during analysis: {str(e)}", None, None

        finally:
            # Cleanup
            if temp_path.exists():
                temp_path.unlink()

    def _format_medical_report(self, report: dict, confidence_info: dict) -> str:
        """Format medical report as markdown."""
        output = "# Medical Diagnosis Report\n\n"

        output += f"## Primary Diagnosis\n**{report.get('primary_diagnosis', 'Unknown')}**\n\n"

        output += f"### Confidence Score\n"
        output += f"**{confidence_info['total_confidence']:.1f}%**\n\n"

        # Confidence breakdown
        output += "#### Confidence Breakdown\n"
        for component, data in confidence_info["components"].items():
            output += f"- **{component.capitalize()}**: {data['score']:.2f} "
            output += f"(weight: {data['weight']:.1f}) - {data['explanation']}\n"

        # Reasoning
        if "reasoning" in report:
            output += f"\n## Clinical Reasoning\n{report['reasoning']}\n\n"

        # Evidence
        if "evidence" in report and report["evidence"]:
            output += "## Supporting Evidence\n"
            for evidence in report["evidence"]:
                output += f"- {evidence}\n"
            output += "\n"

        # Follow-up
        if "follow_up_recommendations" in report and report["follow_up_recommendations"]:
            output += "## Recommended Follow-Up\n"
            for rec in report["follow_up_recommendations"]:
                output += f"- {rec}\n"
            output += "\n"

        # Disclaimer
        output += "\n---\n"
        output += "*⚠️ This is an AI-generated analysis for research purposes only. "
        output += "Always consult qualified healthcare professionals for medical decisions.*\n"

        return output

    def _create_disease_chart(self, disease_dist: dict) -> object:
        """Create disease distribution bar chart."""
        if not disease_dist:
            return None

        fig, ax = plt.subplots(figsize=(8, 5))

        diseases = list(disease_dist.keys())
        counts = list(disease_dist.values())

        ax.barh(diseases, counts, color='#4285f4')
        ax.set_xlabel("Number of Similar Cases")
        ax.set_title("Disease Distribution in Similar Cases")
        ax.grid(axis='x', alpha=0.3)

        plt.tight_layout()
        return fig

    def _get_similar_images(self, similar_cases: list) -> list:
        """Get list of similar case images."""
        images = []

        for case in similar_cases:
            image_path = case["payload"].get("image_path")
            if image_path and Path(image_path).exists():
                images.append((str(image_path), f"Similarity: {case['score']:.2f}"))

        return images if images else None

    def create_interface(self) -> gr.Blocks:
        """Create Gradio interface."""
        with gr.Blocks(title="Medical Fundus RAG - AI Diagnosis System") as interface:
            gr.Markdown(
                """
                # 🔬 Medical Fundus RAG System
                ## Explainable AI for Eye Disease Diagnosis
                
                Upload a fundus photograph to get an AI-powered diagnosis based on similar historical cases.
                """
            )

            with gr.Row():
                with gr.Column(scale=1):
                    gr.Markdown("### Patient Information")
                    
                    image_input = gr.Image(label="Fundus Image", type="numpy")
                    age_input = gr.Number(label="Age", value=None, precision=0)
                    gender_input = gr.Radio(
                        ["Male", "Female"], label="Gender", value=None
                    )
                    eye_input = gr.Radio(
                        ["Left", "Right"], label="Eye", value=None
                    )
                    top_k_input = gr.Slider(
                        1, 20, value=10, step=1, label="Number of Similar Cases"
                    )

                    analyze_btn = gr.Button("Analyze", variant="primary", size="lg")

                with gr.Column(scale=2):
                    gr.Markdown("### Diagnosis Report")
                    report_output = gr.Markdown()

            with gr.Row():
                with gr.Column():
                    gr.Markdown("### Similar Cases")
                    similar_gallery = gr.Gallery(
                        label="Top Similar Cases", columns=3, height="auto"
                    )

                with gr.Column():
                    gr.Markdown("### Disease Distribution")
                    chart_output = gr.Plot()

            # Examples
            gr.Markdown("### Example Cases")
            gr.Examples(
                examples=[
                    ["examples/diabetic_retinopathy.jpg", 65, "Male", "Right", 10],
                    ["examples/glaucoma.jpg", 55, "Female", "Left", 10],
                ],
                inputs=[image_input, age_input, gender_input, eye_input, top_k_input],
                label="Load Example",
            )

            # Connect button
            analyze_btn.click(
                fn=self.analyze_fundus_image,
                inputs=[image_input, age_input, gender_input, eye_input, top_k_input],
                outputs=[report_output, similar_gallery, chart_output],
            )

            gr.Markdown(
                """
                ---
                ### About This System
                - **BiomedCLIP**: Medical image embeddings
                - **Qdrant**: Vector similarity search  
                - **Gemini Pro**: AI reasoning engine
                - **Explainable**: Every diagnosis backed by similar cases
                
                ⚠️ **Disclaimer**: For research and educational purposes only.
                """
            )

        return interface

    def launch(self, share: bool = False) -> None:
        """Launch the Gradio interface."""
        interface = self.create_interface()
        interface.launch(
            server_port=self.config.gradio.server_port,
            share=share or self.config.gradio.share,
            server_name="0.0.0.0",
        )


def main() -> None:
    """Main entry point."""
    app = MedicalRAGInterface()
    app.launch()


if __name__ == "__main__":
    main()
