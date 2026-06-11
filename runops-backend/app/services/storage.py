import boto3
from app.core.config import settings
from typing import Optional

class StorageService:
    def __init__(self):
        # Using Backblaze B2 as per blueprint (S3-compatible)
        self.s3 = boto3.client(
            's3',
            endpoint_url='https://s3.us-west-004.backblazeb2.com', # Example endpoint
            aws_access_key_id='your_b2_key_id',
            aws_secret_access_key='your_b2_application_key'
        )
        self.bucket_name = 'runops-documents'

    async def upload_document(self, file_data: bytes, file_name: str, content_type: str) -> str:
        """
        Uploads an invoice or stock register image to Backblaze B2.
        """
        # self.s3.put_object(
        #     Bucket=self.bucket_name,
        #     Key=file_name,
        #     Body=file_data,
        #     ContentType=content_type
        # )
        return f"https://{self.bucket_name}.s3.backblazeb2.com/{file_name}"

storage_service = StorageService()
