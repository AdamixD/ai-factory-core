from __future__ import annotations

import pytest
from sqlalchemy import Engine, text

from app.core.migrations import NarrowingBlocked, require_fits


@pytest.mark.db
def test_the_database_is_postgresql_16(db_engine: Engine) -> None:
    with db_engine.connect() as connection:
        version = connection.execute(text("SHOW server_version_num")).scalar_one()
    assert str(version).startswith("16"), version


@pytest.mark.db
def test_require_fits_stops_a_narrowing_change_with_rows_that_do_not_fit(db_engine: Engine) -> None:
    with db_engine.begin() as connection:
        connection.execute(text("CREATE TEMP TABLE names (name text)"))
        connection.execute(text("INSERT INTO names VALUES ('short'), ('far too long for ten')"))
        count = "SELECT count(*) FROM names WHERE length(name) > 10"
        with pytest.raises(NarrowingBlocked, match="1 row"):
            require_fits(connection, count)
        assert require_fits(connection, count, conversion="truncate to 10 characters") == 1
