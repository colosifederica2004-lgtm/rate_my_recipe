"""Functions to load the Food.com datasets from CSV files."""

from pathlib import Path

import pandas as pd
import gdown

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

RECIPES_FILE = "RAW_recipes.csv"
INTERACTIONS_FILE = "RAW_interactions.csv"


# Google Drive dataset IDs
GOOGLE_DRIVE_FILES = {
    RECIPES_FILE: "1yxdDImJ79ZbEs22b4h7rq0C_MMvCa6L0",
    INTERACTIONS_FILE: "176MPqdlP2hXtFg1KSsFtFHxpUyMvUkZ3",
}


# Required columns for each dataset
REQUIRED_COLUMNS = {
    RECIPES_FILE: {
        "id",
        "name",
        "minutes",
        "tags",
        "n_ingredients",
    },
    INTERACTIONS_FILE: {
        "user_id",
        "recipe_id",
        "date",
        "rating",
        "review",
    },
}


def ensure_dataset(file_name, data_dir=DATA_DIR):
    """Download a dataset from Google Drive if it is missing."""

    if file_name not in GOOGLE_DRIVE_FILES:
        raise ValueError(f"Unsupported dataset: {file_name}")

    data_dir = Path(data_dir)
    data_dir.mkdir(parents=True, exist_ok=True)

    path = data_dir / file_name

    # Keep local datasets: download only if missing.
    if path.is_file() and path.stat().st_size > 0:
        return path

    file_id = GOOGLE_DRIVE_FILES[file_name]
    temporary_path = data_dir / f"{file_name}.part"

    print(f"Downloading {file_name} from Google Drive...")

    try:
        downloaded = gdown.download(
            id=file_id,
            output=str(temporary_path),
            quiet=False,
        )

        if downloaded is None or not temporary_path.is_file():
            raise RuntimeError("Google Drive download failed.")

        if temporary_path.stat().st_size == 0:
            raise RuntimeError("Downloaded file is empty.")

        # Move the completed download to its final filename.
        temporary_path.replace(path)

        print(f"{file_name} downloaded successfully.")

    except Exception as error:
        if temporary_path.exists():
            temporary_path.unlink()

        raise RuntimeError(
            f"Unable to download {file_name} from Google Drive. "
            "Check that the file is shared with 'Anyone with the link' "
            "as Viewer."
        ) from error

    return path


def load_csv(file_name, data_dir=DATA_DIR, usecols=None):
    """
    Load a Food.com CSV dataset and validate its structure.

    Parameters
    ----------
    file_name : str
        Name of the CSV file.
    data_dir : Path or str, optional
        Directory containing the dataset.
    usecols : list, optional
        Columns to load. If None, all columns are loaded.

    Returns
    -------
    pandas.DataFrame
        Loaded dataset.

    Raises
    ------
    ValueError
        If the filename is unsupported or the dataset is invalid.
    FileNotFoundError
        If the file does not exist.
    """

    if file_name not in REQUIRED_COLUMNS:
        raise ValueError(
            f"Unsupported dataset: {file_name}. "
            f"Available datasets: {list(REQUIRED_COLUMNS)}"
        )

    path = Path(data_dir) / file_name

    path = ensure_dataset(file_name, data_dir)

    try:
        # Read the header first to validate the dataset structure
        header = pd.read_csv(
            path,
            nrows=0,
            encoding="utf-8-sig"
        )

        available_columns = set(header.columns)

        missing_columns = (
            REQUIRED_COLUMNS[file_name] - available_columns
        )

        if missing_columns:
            raise ValueError(
                f"{file_name} is missing required columns: "
                f"{sorted(missing_columns)}"
            )

        # Validate requested columns
        if usecols is not None:
            missing_requested = set(usecols) - available_columns

            if missing_requested:
                raise ValueError(
                    f"Requested columns not found: "
                    f"{sorted(missing_requested)}"
                )

        # Load the actual dataset
        data = pd.read_csv(
            path,
            usecols=usecols,
            encoding="utf-8-sig",
            low_memory=False
        )

    except (pd.errors.ParserError, pd.errors.EmptyDataError,
            UnicodeDecodeError, OSError) as error:

        raise ValueError(
            f"Unable to read {file_name}: {error}"
        ) from error

    # Check for duplicate column names
    if data.columns.duplicated().any():
        raise ValueError(
            f"{file_name} contains duplicate column names."
        )

    return data


def load_recipes(data_dir=DATA_DIR, usecols=None):
    """Load the RAW_recipes.csv dataset."""

    return load_csv(
        RECIPES_FILE,
        data_dir=data_dir,
        usecols=usecols
    )


def load_interactions(data_dir=DATA_DIR, usecols=None):
    """Load the RAW_interactions.csv dataset."""

    return load_csv(
        INTERACTIONS_FILE,
        data_dir=data_dir,
        usecols=usecols
    )
