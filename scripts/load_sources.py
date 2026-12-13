"""Download, verify, load, and validate Pagila / Sakila dumps."""

from __future__ import annotations

import hashlib
import json
import logging
import os
import subprocess
import tarfile
from pathlib import Path
from urllib.request import urlretrieve

LOGGER = logging.getLogger(__name__)

SCRIPTS_DIR = Path("/opt/airflow/scripts")
DOWNLOAD_DIR = Path("/opt/airflow/data/downloads")
CHECKSUMS_FILE = SCRIPTS_DIR / "checksums.txt"
EXPECTED_COUNTS_FILE = SCRIPTS_DIR / "expected_counts.json"

PAGILA_URL = (
    "https://github.com/devrimgunduz/pagila/archive/refs/tags/pagila-v3.1.0.tar.gz"
)
PAGILA_ARCHIVE_NAME = "pagila-pagila-v3.1.0.tar.gz"
PAGILA_EXTRACT_DIR_NAME = "pagila-pagila-v3.1.0"

SAKILA_URL = "https://downloads.mysql.com/docs/sakila-db.tar.gz"
SAKILA_ARCHIVE_NAME = "sakila-db.tar.gz"
SAKILA_EXTRACT_DIR_NAME = "sakila-db"


def _load_checksums() -> dict[str, str]:
    mapping: dict[str, str] = {}
    for line in CHECKSUMS_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        digest, filename = line.split()
        mapping[filename] = digest
    return mapping


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_and_verify(url: str, archive_name: str) -> Path:
    DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
    archive_path = DOWNLOAD_DIR / archive_name
    expected = _load_checksums()[archive_name]

    if archive_path.exists() and _sha256(archive_path) == expected:
        LOGGER.info("Archive already present and verified: %s", archive_path)
        return archive_path

    LOGGER.info("Downloading %s", url)
    urlretrieve(url, archive_path)

    actual = _sha256(archive_path)
    if actual != expected:
        archive_path.unlink(missing_ok=True)
        raise ValueError(
            f"Checksum mismatch for {archive_name}: expected {expected}, got {actual}"
        )
    return archive_path


def extract_archive(archive_path: Path, extract_dir_name: str) -> Path:
    target_dir = DOWNLOAD_DIR / extract_dir_name
    if target_dir.exists():
        LOGGER.info("Extract dir already exists: %s", target_dir)
        return target_dir

    LOGGER.info("Extracting %s", archive_path)
    with tarfile.open(archive_path, "r:gz") as tar:
        tar.extractall(DOWNLOAD_DIR)
    if not target_dir.exists():
        raise FileNotFoundError(f"Expected extract dir not found: {target_dir}")
    return target_dir


def _table_exists_postgres(
    host: str, user: str, password: str, database: str, table: str
) -> bool:
    result = subprocess.run(
        [
            "psql",
            "-h",
            host,
            "-U",
            user,
            "-d",
            database,
            "-tAc",
            f"SELECT to_regclass('public.{table}') IS NOT NULL;",
        ],
        env={**os.environ, "PGPASSWORD": password},
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip() == "t"


def _count_postgres(
    host: str, user: str, password: str, database: str, table: str
) -> int:
    result = subprocess.run(
        [
            "psql",
            "-h",
            host,
            "-U",
            user,
            "-d",
            database,
            "-tAc",
            f"SELECT count(*) FROM {table};",
        ],
        env={**os.environ, "PGPASSWORD": password},
        check=True,
        capture_output=True,
        text=True,
    )
    return int(result.stdout.strip())


def pagila_already_loaded() -> bool:
    host = "postgres"
    user = os.environ["POSTGRES_USER"]
    password = os.environ["POSTGRES_PASSWORD"]
    database = os.environ["POSTGRES_DB"]
    if not _table_exists_postgres(host, user, password, database, "film"):
        return False
    return _count_postgres(host, user, password, database, "film") > 0


def _prepare_pagila_sql(src: Path, owner: str) -> Path:
    """Rewrite OWNER TO postgres so the dump works with POSTGRES_USER=pagila."""
    prepared = src.with_suffix(src.suffix + ".prepared")
    text = src.read_text(encoding="utf-8")
    text = text.replace("OWNER TO postgres;", f"OWNER TO {owner};")
    text = text.replace("Owner: postgres", f"Owner: {owner}")
    prepared.write_text(text, encoding="utf-8")
    return prepared


def _run_psql_file(sql_file: Path) -> None:
    host = "postgres"
    user = os.environ["POSTGRES_USER"]
    password = os.environ["POSTGRES_PASSWORD"]
    database = os.environ["POSTGRES_DB"]
    prepared = _prepare_pagila_sql(sql_file, user)
    LOGGER.info("Applying %s", prepared)
    subprocess.run(
        [
            "psql",
            "-h",
            host,
            "-U",
            user,
            "-d",
            database,
            "-v",
            "ON_ERROR_STOP=1",
            "-f",
            str(prepared),
        ],
        env={**os.environ, "PGPASSWORD": password},
        check=True,
    )


def load_pagila(extract_dir: Path) -> str:
    if pagila_already_loaded():
        LOGGER.info("Pagila already loaded; skipping")
        return "skipped"

    schema = extract_dir / "pagila-schema.sql"
    data = extract_dir / "pagila-data.sql"
    if not schema.exists() or not data.exists():
        raise FileNotFoundError(f"Pagila SQL files not found in {extract_dir}")

    _run_psql_file(schema)
    _run_psql_file(data)
    return "loaded"


def _mysql_table_exists(table: str) -> bool:
    user = "root"
    password = os.environ["MYSQL_ROOT_PASSWORD"]
    database = os.environ["MYSQL_DATABASE"]
    result = subprocess.run(
        [
            "mysql",
            "-h",
            "mysql",
            "-u",
            user,
            f"-p{password}",
            "-N",
            "-e",
            (
                "SELECT COUNT(*) FROM information_schema.tables "
                f"WHERE table_schema='{database}' AND table_name='{table}';"
            ),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip() == "1"


def _count_mysql(table: str) -> int:
    user = "root"
    password = os.environ["MYSQL_ROOT_PASSWORD"]
    database = os.environ["MYSQL_DATABASE"]
    result = subprocess.run(
        [
            "mysql",
            "-h",
            "mysql",
            "-u",
            user,
            f"-p{password}",
            database,
            "-N",
            "-e",
            f"SELECT count(*) FROM {table};",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return int(result.stdout.strip())


def sakila_already_loaded() -> bool:
    if not _mysql_table_exists("film"):
        return False
    return _count_mysql("film") > 0


def _run_mysql_file(sql_file: Path) -> None:
    user = "root"
    password = os.environ["MYSQL_ROOT_PASSWORD"]
    LOGGER.info("Applying %s", sql_file)
    with sql_file.open("rb") as handle:
        subprocess.run(
            [
                "mysql",
                "-h",
                "mysql",
                "-u",
                user,
                f"-p{password}",
                "--binary-mode=1",
            ],
            stdin=handle,
            check=True,
        )


def load_sakila(extract_dir: Path) -> str:
    if sakila_already_loaded():
        LOGGER.info("Sakila already loaded; skipping")
        return "skipped"

    schema = extract_dir / "sakila-schema.sql"
    data = extract_dir / "sakila-data.sql"
    if not schema.exists() or not data.exists():
        raise FileNotFoundError(f"Sakila SQL files not found in {extract_dir}")

    _run_mysql_file(schema)
    _run_mysql_file(data)
    return "loaded"


def verify_counts(source_key: str) -> None:
    expected_all = json.loads(EXPECTED_COUNTS_FILE.read_text(encoding="utf-8"))
    expected = expected_all[source_key]
    mismatches: list[str] = []

    for table, expected_count in expected.items():
        if source_key == "pagila":
            actual = _count_postgres(
                "postgres",
                os.environ["POSTGRES_USER"],
                os.environ["POSTGRES_PASSWORD"],
                os.environ["POSTGRES_DB"],
                table,
            )
        else:
            actual = _count_mysql(table)

        if actual != expected_count:
            mismatches.append(f"{table}: expected {expected_count}, got {actual}")

    if mismatches:
        raise ValueError(
            f"Row count mismatch for {source_key}: " + "; ".join(mismatches)
        )
    LOGGER.info("Row counts verified for %s", source_key)


def download_pagila() -> str:
    path = download_and_verify(PAGILA_URL, PAGILA_ARCHIVE_NAME)
    return str(path)


def extract_pagila() -> str:
    archive = DOWNLOAD_DIR / PAGILA_ARCHIVE_NAME
    path = extract_archive(archive, PAGILA_EXTRACT_DIR_NAME)
    return str(path)


def download_sakila() -> str:
    path = download_and_verify(SAKILA_URL, SAKILA_ARCHIVE_NAME)
    return str(path)


def extract_sakila() -> str:
    archive = DOWNLOAD_DIR / SAKILA_ARCHIVE_NAME
    path = extract_archive(archive, SAKILA_EXTRACT_DIR_NAME)
    return str(path)


def load_pagila_task() -> str:
    return load_pagila(DOWNLOAD_DIR / PAGILA_EXTRACT_DIR_NAME)


def load_sakila_task() -> str:
    return load_sakila(DOWNLOAD_DIR / SAKILA_EXTRACT_DIR_NAME)


def verify_pagila_task() -> None:
    verify_counts("pagila")


def verify_sakila_task() -> None:
    verify_counts("sakila")
