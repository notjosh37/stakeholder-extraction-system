"""
Claude API-based extraction service
"""
import json
from typing import Dict, Any
from anthropic import Anthropic
from app.core.config import settings
from app.schemas.extraction_schemas import ExtractionResult


EXTRACTION_PROMPT = """
You are an expert at extracting structured information from stakeholder communications for natural resource companies.

Analyze the following communication document and extract all relevant information according to the schema provided.

DOCUMENT:
{document_text}

Extract the following information:

1. **Communication Metadata**:
   - Type of communication (email, letter, meeting minutes, phone call, etc.)
   - Subject or title
   - Date of communication
   - List of participants/attendees

2. **Stakeholders**:
   - Names and organizations of all stakeholders mentioned
   - Their roles and contact information if available
   - Stakeholder type (community, indigenous, NGO, government, industry, etc.)
   - Geographic location

3. **Issues and Concerns**:
   - All issues, concerns, or complaints raised
   - Category (environmental, social, economic, regulatory, health/safety, cultural, land rights)
   - Severity assessment (low, medium, high, critical)
   - Affected locations
   - Supporting evidence mentioned

4. **Commitments**:
   - Any commitments or agreements made by the company
   - Who is responsible
   - Deadlines or timeframes
   - How they will be verified

5. **Action Items**:
   - Specific actions to be taken
   - Who is assigned
   - Deadlines
   - Priority levels

6. **Geographic References**:
   - All locations, sites, facilities, or regions mentioned
   - Context about these locations

7. **Regulatory References**:
   - Any regulations, laws, permits, or compliance requirements mentioned
   - Regulatory bodies or agencies
   - Compliance status if mentioned

8. **Sentiment Analysis**:
   - Overall sentiment (positive, neutral, negative, concerned, angry, supportive)
   - Key phrases indicating sentiment
   - Level of concern (low, medium, high)

9. **Summary**:
   - Brief summary of the communication (2-3 sentences)
   - Key points (bullet list)

10. **Flags**:
   - Does this require immediate attention?
   - Does it contain a formal grievance?
   - Is follow-up required?

For each extracted item, provide a confidence score (0.0 to 1.0) indicating how certain you are about the extraction.

Return your response as valid JSON matching this structure:
{schema}

IMPORTANT:
- Extract ALL stakeholders, issues, and commitments mentioned
- Be thorough and accurate
- Include confidence scores for quality control
- Use null for missing optional fields
- Dates should be in ISO format (YYYY-MM-DD) when possible
- If you cannot determine something with confidence, mark it as null and provide a lower confidence score
"""


class ClaudeExtractor:
    """
    Service for extracting information from documents using Claude API
    """

    def __init__(self):
        self.client = Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        self.model = settings.ANTHROPIC_MODEL
        self.max_tokens = settings.ANTHROPIC_MAX_TOKENS

    def extract_information(self, document_text: str, metadata: Dict[str, Any] = None) -> ExtractionResult:
        """
        Extract structured information from a document

        Args:
            document_text: The text content of the document
            metadata: Optional metadata about the document (filename, source, etc.)

        Returns:
            ExtractionResult: Structured extraction result
        """
        # Get the JSON schema for the response
        schema = ExtractionResult.model_json_schema()

        # Format the prompt
        prompt = EXTRACTION_PROMPT.format(
            document_text=document_text,
            schema=json.dumps(schema, indent=2)
        )

        # Call Claude API
        response = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        # Extract the JSON response
        response_text = response.content[0].text

        # Parse JSON (handle potential markdown code blocks)
        if "```json" in response_text:
            json_start = response_text.find("```json") + 7
            json_end = response_text.find("```", json_start)
            json_text = response_text[json_start:json_end].strip()
        elif "```" in response_text:
            json_start = response_text.find("```") + 3
            json_end = response_text.find("```", json_start)
            json_text = response_text[json_start:json_end].strip()
        else:
            json_text = response_text.strip()

        # Parse and validate against schema
        try:
            extraction_data = json.loads(json_text)
        except json.JSONDecodeError as e:
            print(f"JSON Parse Error: {e}")
            print(f"Response text length: {len(response_text)}")
            print(f"First 500 chars: {response_text[:500]}")
            print(f"Last 500 chars: {response_text[-500:]}")
            raise ValueError(f"Failed to parse JSON from Claude response: {e}")

        result = ExtractionResult(**extraction_data)

        return result

    def extract_from_document_batch(self, documents: list[str]) -> list[ExtractionResult]:
        """
        Extract information from multiple documents

        Args:
            documents: List of document texts

        Returns:
            List of extraction results
        """
        results = []
        for doc_text in documents:
            try:
                result = self.extract_information(doc_text)
                results.append(result)
            except Exception as e:
                print(f"Error extracting from document: {e}")
                # Could implement error handling/retry logic here
                continue

        return results


# Singleton instance
extractor = ClaudeExtractor()
