import csv
import io
from typing import Tuple

import pandas as pd
from fastapi import HTTPException, UploadFile, status


def validate_csv_upload(file: UploadFile, content: bytes, max_bytes: int) -> pd.DataFrame:
    """Validate uploaded CSV filename, size, encoding, and parse into a DataFrame."""
    filename = (file.filename or "").strip()
    if not filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only CSV (.csv) files are supported.",
        )

    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty.",
        )

    if len(content) > max_bytes:
        max_mb = max_bytes // (1024 * 1024)
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds the maximum allowed size of {max_mb} MB.",
        )

    df = read_csv_bytes(content)
    if df.empty or len(df.columns) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="CSV must contain a header row, at least 2 columns, and at least 1 data row.",
        )
    return df


def read_csv_bytes(content: bytes) -> pd.DataFrame:
    """Decode CSV bytes safely with UTF-8/UTF-8-SIG/Latin-1 fallback and delimiter auto-detection."""
    for encoding in ("utf-8-sig", "utf-8", "latin-1"):
        try:
            text = content.decode(encoding)
            sample = text[:8192]
            sep = ","
            try:
                dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
                sep = dialect.delimiter
            except csv.Error:
                first_line = sample.splitlines()[0] if sample.splitlines() else ""
                if first_line.count(";") > first_line.count(","):
                    sep = ";"
                elif first_line.count("\t") > first_line.count(","):
                    sep = "\t"
            return pd.read_csv(io.StringIO(text), sep=sep, low_memory=False)
        except UnicodeDecodeError:
            continue
        except pd.errors.ParserError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Malformed CSV file: {exc}",
            ) from exc
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Unable to decode CSV file encoding (expected UTF-8 or Latin-1).",
    )


def validate_coordinate_pair(lat: object, lon: object) -> Tuple[float | None, float | None]:
    """Validate geographical coordinates without fabricating missing values."""
    try:
        if pd.isna(lat) or pd.isna(lon):
            return None, None
        lat_f = float(lat)
        lon_f = float(lon)
    except (TypeError, ValueError):
        return None, None

    if not (-90.0 <= lat_f <= 90.0 and -180.0 <= lon_f <= 180.0):
        return None, None
    if abs(lat_f) < 1e-6 and abs(lon_f) < 1e-6:
        return None, None
    return round(lat_f, 6), round(lon_f, 6)
