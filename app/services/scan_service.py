from uuid import UUID

import requests
from bs4 import BeautifulSoup
from fastapi import HTTPException

from app.repositories.scan_repository import ScanRepository
from app.services.scanner import analyze_agreement


class ScanService:
    def __init__(self, db):
        self.scans = ScanRepository(db)

    def create_scan(self, user_id: UUID, title: str, text: str):
        analysis = analyze_agreement(text)
        return self.scans.create_scan(
            user_id=user_id,
            title=title,
            input_text=text,
            analysis=analysis,
        )

    def create_scan_from_url(self, user_id: UUID, title: str, url: str):
        """
        Fetches a URL, strips HTML tags, and analyzes the extracted text.
        """
        try:
            response = requests.get(
                url,
                headers={"User-Agent": "AgreementRiskScanner/1.0"},
                timeout=10,
            )
            response.raise_for_status()
        except requests.Timeout:
            raise HTTPException(
                status_code=504,
                detail="The website took too long to respond."
            )
        except requests.RequestException:
            raise HTTPException(
                status_code=400,
                detail="Unable to fetch the provided URL."
            )

        soup = BeautifulSoup(response.text, "html.parser")

        # Remove script/style tags which contain no readable text
        for script in soup(["script", "style", "header", "footer", "nav"]):
            script.decompose()

        text = soup.get_text(separator="\n", strip=True)

        if not text:
            raise HTTPException(
                status_code=400,
                detail="No readable text found at this URL."
            )

        return self.create_scan(
            user_id=user_id,
            title=title or url,
            text=text,
        )

    def list_scans(self, user_id: UUID, offset: int = 0, limit: int = 20):
        return self.scans.list_by_user(user_id=user_id, offset=offset, limit=limit)

    def count_scans(self, user_id: UUID) -> int:
        return self.scans.count_by_user(user_id)

    def get_scan(self, scan_id: UUID, user_id: UUID):
        return self.scans.get_by_id(scan_id=scan_id, user_id=user_id)

    def delete_scan(self, scan_id: UUID, user_id: UUID) -> bool:
        return self.scans.delete(scan_id=scan_id, user_id=user_id)