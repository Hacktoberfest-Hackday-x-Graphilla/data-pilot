import json
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
import pandas as pd

from app.config import settings
from app.models.schemas import DatasetSummary

_UUID_RE = re.compile(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")


class DatasetStore:
    """In-memory dataset cache backed by disk persistence across server restarts."""

    def __init__(self, storage_dir: Optional[Path | str] = None):
        self._datasets: dict[str, dict] = {}
        self._storage_dir = Path(storage_dir) if storage_dir is not None else Path(settings.DATASET_STORAGE_DIR)
        self._storage_dir.mkdir(parents=True, exist_ok=True)

    def _is_valid_id(self, dataset_id: str) -> bool:
        return bool(isinstance(dataset_id, str) and _UUID_RE.match(dataset_id))

    def _paths_for(self, dataset_id: str) -> tuple[Path, Path]:
        return (
            self._storage_dir / f"{dataset_id}.meta.json",
            self._storage_dir / f"{dataset_id}.pkl",
        )

    def _persist_entry(self, dataset_id: str, entry: dict) -> None:
        meta_path, data_path = self._paths_for(dataset_id)
        df: pd.DataFrame = entry["df"]
        meta_payload = {
            "dataset_id": dataset_id,
            "filename": entry["filename"],
            "created_at": entry["created_at"],
            "memory_mb": entry["memory_mb"],
            "row_count": len(df),
            "column_count": len(df.columns),
            "columns": [str(c) for c in df.columns],
        }
        self._storage_dir.mkdir(parents=True, exist_ok=True)
        df.to_pickle(data_path)
        meta_path.write_text(json.dumps(meta_payload), encoding="utf-8")

    def _load_entry_from_disk(self, dataset_id: str) -> Optional[dict]:
        if not self._is_valid_id(dataset_id):
            return None
        meta_path, data_path = self._paths_for(dataset_id)
        if not meta_path.exists() or not data_path.exists():
            return None
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            df = pd.read_pickle(data_path)
            entry = {
                "df": df,
                "filename": meta["filename"],
                "created_at": meta["created_at"],
                "memory_mb": meta["memory_mb"],
            }
            self._datasets[dataset_id] = entry
            return entry
        except Exception:
            return None

    def add_dataset(self, df: pd.DataFrame, filename: str) -> DatasetSummary:
        dataset_id = str(uuid.uuid4())
        created_at = datetime.now(timezone.utc).isoformat()
        memory_mb = round(df.memory_usage(deep=True).sum() / (1024 * 1024), 3)

        entry = {
            "df": df,
            "filename": filename,
            "created_at": created_at,
            "memory_mb": memory_mb,
        }
        self._datasets[dataset_id] = entry
        self._persist_entry(dataset_id, entry)

        return DatasetSummary(
            dataset_id=dataset_id,
            filename=filename,
            row_count=len(df),
            column_count=len(df.columns),
            columns=[str(c) for c in df.columns],
            memory_mb=memory_mb,
            created_at=created_at,
        )

    def get_dataset(self, dataset_id: str) -> Optional[pd.DataFrame]:
        entry = self._datasets.get(dataset_id) or self._load_entry_from_disk(dataset_id)
        if entry:
            return entry["df"]
        return None

    def get_metadata(self, dataset_id: str) -> Optional[dict]:
        entry = self._datasets.get(dataset_id)
        if entry:
            return {
                "dataset_id": dataset_id,
                "filename": entry["filename"],
                "created_at": entry["created_at"],
                "memory_mb": entry["memory_mb"],
                "row_count": len(entry["df"]),
                "column_count": len(entry["df"].columns),
                "columns": [str(c) for c in entry["df"].columns],
            }
        if not self._is_valid_id(dataset_id):
            return None
        meta_path, data_path = self._paths_for(dataset_id)
        if meta_path.exists() and data_path.exists():
            try:
                return json.loads(meta_path.read_text(encoding="utf-8"))
            except Exception:
                return None
        return None

    def list_datasets(self) -> list[DatasetSummary]:
        summaries_by_id: dict[str, DatasetSummary] = {}
        for dataset_id, entry in self._datasets.items():
            df = entry["df"]
            summaries_by_id[dataset_id] = DatasetSummary(
                dataset_id=dataset_id,
                filename=entry["filename"],
                row_count=len(df),
                column_count=len(df.columns),
                columns=[str(c) for c in df.columns],
                memory_mb=entry["memory_mb"],
                created_at=entry["created_at"],
            )

        if self._storage_dir.exists():
            for meta_path in sorted(self._storage_dir.glob("*.meta.json")):
                dataset_id = meta_path.name[:-len(".meta.json")]
                if dataset_id in summaries_by_id or not self._is_valid_id(dataset_id):
                    continue
                meta = self.get_metadata(dataset_id)
                if meta:
                    summaries_by_id[dataset_id] = DatasetSummary(**meta)

        return list(summaries_by_id.values())

    def delete_dataset(self, dataset_id: str) -> bool:
        existed = dataset_id in self._datasets
        if existed:
            del self._datasets[dataset_id]
        if self._is_valid_id(dataset_id):
            meta_path, data_path = self._paths_for(dataset_id)
            if meta_path.exists():
                meta_path.unlink(missing_ok=True)
                existed = True
            if data_path.exists():
                data_path.unlink(missing_ok=True)
                existed = True
        return existed

    def clear(self):
        self._datasets.clear()
        if self._storage_dir.exists():
            for path in self._storage_dir.glob("*.meta.json"):
                path.unlink(missing_ok=True)
            for path in self._storage_dir.glob("*.pkl"):
                path.unlink(missing_ok=True)


dataset_store = DatasetStore()
