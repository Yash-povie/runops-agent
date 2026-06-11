from anthropic import Anthropic
from app.core.config import settings
import base64

class VisionService:
    def __init__(self):
        self.client = Anthropic(api_key=settings.ANTHROPIC_API_KEY)

    async def digitize_document(self, image_data: bytes, mime_type: str = "image/jpeg") -> str:
        """
        Send an image of a stock register or invoice to Claude for digitization.
        Returns a structured text/JSON representation of the document.
        """
        # Encode image to base64
        base64_image = base64.b64encode(image_data).decode("utf-8")

        # In a real app, this would be an async call to Anthropic
        # For now, we simulate the OCR outcome
        return """
        Digitized Stock Register Entry:
        - Product: Polyester 150D
        - Opening Stock: 5.2 MT
        - Received: 3.0 MT
        - Dispatched: 0.1 MT
        - Closing Stock: 8.1 MT
        """

vision_service = VisionService()
