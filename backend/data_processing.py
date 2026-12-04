"""
Data Ingestion and Processing Engine (Dynamic & Backward-Compatible)
-------------------------------------------------------------------------------
Loads, inspects, validates, cleans, and derives change statistics for any
coastal erosion or time-series survey dataset.

Supports dynamic column mappings (Time, Location, Target) as well as the
built-in standard dataset schema (Year, Segment, ShorelinePosition_m).
"""

from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd

REQUIRED_COLUMNS = ["Year", "Segment", "ShorelinePosition_m"]


def read_csv_safely(csv_path: str) -> pd.DataFrame:
    """Read a CSV file with fallback encoding and cleaned column names."""
    try:
        df = pd.read_csv(csv_path, encoding="utf-8-sig")
    except UnicodeDecodeError:
        df = pd.read_csv(csv_path, encoding="latin1")

    # Clean whitespace in column names
    df.columns = [str(c).strip() for c in df.columns]
    return df


def _normalize_col(name: str) -> str:
    """Normalize a column name for keyword matching without mutating the original name."""
    return str(name).strip().lower().replace(" ", "_").replace("-", "_")


def _match_column(
    candidates: List[str],
    keywords: List[str],
    exclude: Optional[set] = None,
) -> Optional[str]:
    """Match the best column from candidates: exact normalized matches first, then substring matches."""
    excluded = exclude or set()
    pool = [c for c in candidates if c not in excluded]
    if not pool:
        return None

    # 1. Exact normalized match
    for kw in keywords:
        for col in pool:
            if _normalize_col(col) == kw:
                return col

    # 2. Substring match
    for kw in keywords:
        for col in pool:
            if kw in _normalize_col(col):
                return col

    return None


def detect_location_column(
    all_columns: List[str],
    text_columns: Optional[List[str]] = None,
    numeric_columns: Optional[List[str]] = None,
    exclude: Optional[set] = None,
) -> Optional[str]:
    """Dynamically detect a location/segment column from arbitrary CSV headers."""
    location_keywords = [
        "location",
        "segment",
        "coastal_segment",
        "site_name",
        "area",
        "site",
        "beach",
        "transect",
        "region",
        "station",
        "place",
        "zone",
        "reach",
    ]
    excluded = exclude or set()

    # Prefer text/categorical columns first so numeric metrics like Area_SqKm don't shadow Location
    if text_columns:
        matched = _match_column(text_columns, location_keywords, exclude=excluded)
        if matched:
            return matched

    matched = _match_column(all_columns, location_keywords, exclude=excluded)
    if matched:
        return matched

    if text_columns:
        ignored_text = {"datasource", "data_source", "source", "notes", "comment", "comments", "remarks"}
        fallback_text = [
            c for c in text_columns
            if c not in excluded and _normalize_col(c) not in ignored_text
        ]
        if fallback_text:
            return fallback_text[0]

    return None


def inspect_dataset(csv_path: str) -> Dict[str, Any]:
    """
    Inspect an uploaded CSV dataset:
      - Detects all column names (preserving original names).
      - Infers column data types (numeric vs text/categorical).
      - Extracts first 10 rows preview.
      - Computes intelligent auto-mapping suggestions for Time, Location, and Target.
      - Discovers available location segments.
    """
    df = read_csv_safely(csv_path)
    all_columns = list(df.columns)

    numeric_columns: List[str] = []
    text_columns: List[str] = []
    column_types: Dict[str, str] = {}

    for col in all_columns:
        series_clean = df[col].dropna()
        if len(series_clean) == 0:
            column_types[col] = "empty"
            continue

        # Try converting to numeric
        numeric_series = pd.to_numeric(series_clean, errors="coerce")
        valid_numeric_ratio = numeric_series.notna().sum() / len(series_clean)

        if valid_numeric_ratio >= 0.7:
            numeric_columns.append(col)
            column_types[col] = "numeric"
        else:
            text_columns.append(col)
            column_types[col] = "text"

    # Preview first 10 rows (formatted cleanly for JSON)
    preview_df = df.head(10).replace({np.nan: None})
    preview_rows = preview_df.to_dict(orient="records")

    # Auto-detection heuristic for Time column
    time_keywords = ["year", "date", "time", "period", "survey_year", "yr", "timestamp"]
    suggested_time = _match_column(all_columns, time_keywords)
    if not suggested_time and numeric_columns:
        suggested_time = numeric_columns[0]

    # Auto-detection heuristic for Location column (never hardcoded to "Segment")
    time_excluded = {suggested_time} if suggested_time else set()
    suggested_location = detect_location_column(
        all_columns=all_columns,
        text_columns=text_columns,
        numeric_columns=numeric_columns,
        exclude=time_excluded,
    )

    # Auto-detection heuristic for Target column
    target_keywords = [
        "shoreline_position",
        "shorelineposition_m",
        "shorelineposition",
        "shoreline_pos",
        "beach_width",
        "erosion_rate",
        "erosionrate_m_per_yr",
        "shoreline_change",
        "position",
        "retreat",
        "width",
        "distance",
        "rate",
        "change",
    ]
    target_excluded = set(time_excluded)
    if suggested_location:
        target_excluded.add(suggested_location)

    suggested_target = _match_column(numeric_columns, target_keywords, exclude=target_excluded)
    if not suggested_target and numeric_columns:
        coord_cols = {"latitude", "longitude", "lat", "lng", "lon"}
        available_numeric = [
            c for c in numeric_columns
            if c not in target_excluded and _normalize_col(c) not in coord_cols
        ]
        if not available_numeric:
            available_numeric = [c for c in numeric_columns if c not in target_excluded]
        suggested_target = available_numeric[0] if available_numeric else numeric_columns[0]

    # Extract unique values for location column if present
    locations: List[str] = []
    if suggested_location and suggested_location in df.columns:
        raw_locs = df[suggested_location].dropna().astype(str).str.strip().unique()
        locations = sorted([loc for loc in raw_locs if loc and loc.lower() != "nan"])

    return {
        "columns": all_columns,
        "numericColumns": numeric_columns,
        "textColumns": text_columns,
        "columnTypes": column_types,
        "preview": preview_rows,
        "rowCount": int(len(df)),
        "autoMapping": {
            "timeColumn": suggested_time or (all_columns[0] if all_columns else ""),
            "locationColumn": suggested_location or "",
            "targetColumn": suggested_target or (numeric_columns[0] if numeric_columns else "")
        },
        "locations": locations
    }


def clean_dynamic_data(
    df: pd.DataFrame,
    time_col: str,
    target_col: str,
    location_col: Optional[str] = None,
    location_val: Optional[str] = None,
    min_records: int = 5
) -> pd.DataFrame:
    """
    Clean dataset dynamically based on mapped columns:
      - Validates selected columns exist.
      - Filters by location if a location column and segment are specified.
      - Converts Time and Target columns to numeric.
      - Drops missing / NaN values.
      - Drops duplicate (Time, Location) records.
      - Sorts chronologically by Time.
      - Enforces minimum valid records requirement (default: 5).
    """
    work = df.copy()
    work.columns = [str(c).strip() for c in work.columns]

    if time_col not in work.columns:
        raise ValueError(f"Selected Time column '{time_col}' was not found in dataset. Available: {', '.join(work.columns)}")
    if target_col not in work.columns:
        raise ValueError(f"Selected Target column '{target_col}' was not found in dataset. Available: {', '.join(work.columns)}")

    # Location filtering logic
    actual_location = "All Locations"
    available_locations = []

    if location_col and str(location_col).strip() and str(location_col).strip().lower() != "none" and location_col in work.columns:
        raw_loc = work[location_col].where(work[location_col].notna(), "").astype(str).str.strip()
        work[location_col] = raw_loc
        available_locations = sorted(list({v for v in raw_loc if v}))

        if location_val and str(location_val).strip() and str(location_val).strip() != "ALL":
            loc_clean = str(location_val).strip()
            matched = work[work[location_col].str.lower() == loc_clean.lower()]
            if matched.empty:
                raise ValueError(
                    f"Location '{loc_clean}' was not found under column '{location_col}'. "
                    f"Available locations: {', '.join(available_locations[:10])}"
                )
            work = matched
            actual_location = work[location_col].iloc[0]
        elif len(available_locations) == 1:
            actual_location = available_locations[0]
            work = work[work[location_col] == actual_location]
        elif len(available_locations) > 1:
            # If multiple locations exist but none specified, ask user to select
            if location_val != "ALL":
                raise ValueError(
                    f"Multiple locations found in '{location_col}' ({', '.join(available_locations[:8])}). "
                    f"Please select a specific location/segment to analyze."
                )
            actual_location = "All Locations (Aggregated)"
    elif location_col and location_col not in work.columns and str(location_col).strip().lower() != "none":
        raise ValueError(f"Location column '{location_col}' not found in dataset.")

    # Time column numeric parsing (prefer direct numeric values like years before date parsing)
    numeric_time = pd.to_numeric(work[time_col], errors="coerce")
    if numeric_time.notna().sum() > len(work) * 0.7:
        work["_NumericTime"] = numeric_time
    else:
        raw_time = work[time_col].astype(str)
        parsed_dates = pd.to_datetime(raw_time, errors="coerce")
        if parsed_dates.notna().sum() > len(work) * 0.7:
            valid_dates = parsed_dates.dropna()
            if len(valid_dates) > 0 and (valid_dates.dt.month == 1).all() and (valid_dates.dt.day == 1).all():
                work["_NumericTime"] = parsed_dates.dt.year
            else:
                work["_NumericTime"] = parsed_dates.dt.year + ((parsed_dates.dt.dayofyear - 1) / 365.25)
        else:
            work["_NumericTime"] = numeric_time

    # Target column numeric conversion
    work["_NumericTarget"] = pd.to_numeric(work[target_col], errors="coerce")

    before_invalid = len(work)
    work = work.dropna(subset=["_NumericTime", "_NumericTarget"])
    dropped_invalid = before_invalid - len(work)

    # Check duplicates
    before_dupes = len(work)
    if location_col and location_col in work.columns:
        work = work.drop_duplicates(subset=["_NumericTime", location_col], keep="first")
    else:
        work = work.drop_duplicates(subset=["_NumericTime"], keep="first")
    dropped_dupes = before_dupes - len(work)

    # Sort chronologically
    work = work.sort_values("_NumericTime").reset_index(drop=True)

    if len(work) < min_records:
        raise ValueError(
            f"At least {min_records} valid historical records are required for predictive trend analysis. "
            f"Found {len(work)} valid records for '{actual_location}' after cleaning."
        )

    # Assign standardized working columns for analysis while preserving original
    work["StandardTime"] = work["_NumericTime"]
    work["StandardTarget"] = work["_NumericTarget"]

    work.attrs["segment_name"] = actual_location
    work.attrs["time_col"] = time_col
    work.attrs["target_col"] = target_col
    work.attrs["location_col"] = location_col
    work.attrs["dropped_invalid_rows"] = dropped_invalid
    work.attrs["dropped_duplicate_rows"] = dropped_dupes
    work.attrs["available_segments"] = available_locations

    return work


def compute_dynamic_changes(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute delta change and rate of change between consecutive time steps dynamically:
      - Change = Target[t] - Target[t-1]
      - Rate = Change / (Time[t] - Time[t-1])
    """
    work = df.copy()
    time_s = work["StandardTime"]
    target_s = work["StandardTarget"]

    work["DeltaChange"] = target_s.diff().fillna(0.0)
    work["TimeElapsed"] = time_s.diff().fillna(0.0)

    time_elapsed = work["TimeElapsed"].replace(0, 1)
    # Rate of change per unit time
    work["RateOfChange"] = (work["DeltaChange"] / time_elapsed).round(3).fillna(0.0)
    work.loc[work.index[0], ["DeltaChange", "RateOfChange", "TimeElapsed"]] = 0.0
    return work


def process_dynamic(
    csv_path: str,
    time_col: str,
    target_col: str,
    location_col: Optional[str] = None,
    location_val: Optional[str] = None,
    min_records: int = 5
) -> pd.DataFrame:
    """Full dynamic data processing pipeline: read -> clean -> compute changes."""
    raw = read_csv_safely(csv_path)
    cleaned = clean_dynamic_data(
        raw,
        time_col=time_col,
        target_col=target_col,
        location_col=location_col,
        location_val=location_val,
        min_records=min_records
    )
    return compute_dynamic_changes(cleaned)


# ==============================================================================
# Backward Compatibility Wrappers for Existing Code
# ==============================================================================

def load_data(csv_path: str) -> pd.DataFrame:
    """Legacy loader with strict REQUIRED_COLUMNS check."""
    df = read_csv_safely(csv_path)
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(
            f"Input CSV is missing required column(s): {', '.join(missing)}. "
            f"Found columns: {', '.join(df.columns)}. "
            f"Required columns are: {', '.join(REQUIRED_COLUMNS)}"
        )
    return df


def get_segments(csv_path: str, location_col: Optional[str] = None) -> List[str]:
    """Extract unique location values using explicit or dynamically detected location column."""
    try:
        df = read_csv_safely(csv_path)
        if location_col and location_col in df.columns:
            segments = [str(s).strip() for s in df[location_col].dropna().unique() if str(s).strip() and str(s).strip().lower() != "nan"]
            return sorted(list(set(segments)))

        insp = inspect_dataset(csv_path)
        return insp.get("locations", [])
    except Exception:
        return []


def clean_data(df: pd.DataFrame, segment: Optional[str] = None) -> pd.DataFrame:
    """Legacy cleaner with dynamic fallback for location column."""
    detected_loc = detect_location_column(list(df.columns))
    cleaned = clean_dynamic_data(
        df,
        time_col="Year",
        target_col="ShorelinePosition_m",
        location_col=detected_loc,
        location_val=segment,
        min_records=2  # legacy allowed 2
    )
    cleaned["Year"] = cleaned["StandardTime"].astype(int)
    cleaned["ShorelinePosition_m"] = cleaned["StandardTarget"]
    return cleaned


def compute_changes(df: pd.DataFrame) -> pd.DataFrame:
    """Legacy change computer."""
    dynamic_df = compute_dynamic_changes(df)
    dynamic_df["ShorelineChange_m"] = dynamic_df["DeltaChange"].fillna(0.0)
    dynamic_df["YearsElapsed"] = dynamic_df["TimeElapsed"].fillna(0.0)
    dynamic_df["ErosionRate_m_per_yr"] = (-dynamic_df["DeltaChange"] / dynamic_df["YearsElapsed"].replace(0, 1)).round(3).fillna(0.0)
    dynamic_df.loc[dynamic_df.index[0], ["ShorelineChange_m", "ErosionRate_m_per_yr", "YearsElapsed", "TimeElapsed", "DeltaChange", "RateOfChange"]] = 0.0
    return dynamic_df


def process(csv_path: str, segment: Optional[str] = None) -> pd.DataFrame:
    """Legacy process pipeline."""
    raw = load_data(csv_path)
    cleaned = clean_data(raw, segment=segment)
    return compute_changes(cleaned)
