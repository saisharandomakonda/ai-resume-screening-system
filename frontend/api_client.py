from __future__ import annotations

from typing import Any, Iterable

import requests


class ApiError(RuntimeError):
    pass


class ResumeScreeningApi:
    def __init__(self, base_url: str = "http://127.0.0.1:8000"):
        self.base_url = base_url.rstrip("/")

    def _handle(self, response: requests.Response) -> Any:
        if response.ok:
            content_type = response.headers.get("content-type", "")
            if "application/json" in content_type:
                return response.json()
            return response.content
        try:
            detail = response.json().get("detail", response.text)
        except ValueError:
            detail = response.text
        raise ApiError(str(detail))

    def health(self) -> dict[str, Any]:
        return self._handle(requests.get(f"{self.base_url}/", timeout=10))

    def create_job_description(self, title: str, description: str) -> dict[str, Any]:
        return self._handle(
            requests.post(
                f"{self.base_url}/job-description",
                json={"title": title, "description": description},
                timeout=30,
            )
        )

    def get_job_description(self) -> dict[str, Any] | None:
        response = requests.get(f"{self.base_url}/job-description", timeout=10)
        if response.status_code == 404:
            return None
        return self._handle(response)

    def upload_resumes(self, uploaded_files: Iterable[Any]) -> dict[str, Any]:
        files = [
            ("files", (file.name, file.getvalue(), file.type or "application/octet-stream"))
            for file in uploaded_files
        ]
        return self._handle(requests.post(f"{self.base_url}/upload-resumes", files=files, timeout=120))

    def get_candidates(self) -> list[dict[str, Any]]:
        return self._handle(requests.get(f"{self.base_url}/candidates", timeout=30))

    def get_candidate(self, candidate_id: int) -> dict[str, Any]:
        return self._handle(requests.get(f"{self.base_url}/candidates/{candidate_id}", timeout=30))

    def get_rankings(self) -> list[dict[str, Any]]:
        return self._handle(requests.get(f"{self.base_url}/rankings", timeout=30))

    def export_csv(self) -> bytes:
        return self._handle(requests.get(f"{self.base_url}/export-csv", timeout=30))

