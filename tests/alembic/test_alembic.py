# -*- coding: utf-8 -*-
#
# This file is part of Invenio.
# Copyright (C) 2022 CERN.
# Copyright (C) 2024 Graz University of Technology.
#
# Invenio is free software; you can redistribute it and/or modify it
# under the terms of the MIT License; see LICENSE file for more details.

"""Test alembic recipes for Invenio-pages."""

import pytest
from invenio_db.utils import alembic_test_context, drop_alembic_version_table


def test_alembic(base_app, db):
    """Test alembic recipes."""
    print("ALEMBIC_TEST started")
    ext = base_app.extensions["invenio-db"]

    if db.engine.name == "sqlite":
        raise pytest.skip("Upgrades are not supported on SQLite.")

    print("ALEMBIC_TEST getting context")
    base_app.config["ALEMBIC_CONTEXT"] = alembic_test_context()
    print("ALEMBIC_TEST have context")
    print("ALEMBIC_TEST enumerating tables")
    # Check that this package's SQLAlchemy models have been properly registered
    tables = [x for x in db.metadata.tables]

    assert "pages_page" in tables
    assert "pages_pagelist" in tables
    assert "pages_page_version" in tables
    assert "pages_pagelist_version" in tables
    print("ALEMBIC_TEST checked tables")

    print("ALEMBIC_TEST comparing metadata")
    # Check that Alembic agrees that there's no further tables to create.
    assert len(ext.alembic.compare_metadata()) == 0
    print("ALEMBIC_TEST compared metadata")

    # Drop everything and recreate tables all with Alembic
    print("ALEMBIC_TEST dropping all tables")
    db.drop_all()
    print("ALEMBIC_TEST dropped all tables")
    print("ALEMBIC_TEST dropping alembic version table")
    drop_alembic_version_table()
    print("ALEMBIC_TEST dropped alembic version table")
    print("ALEMBIC_TEST upgrading alembic")
    ext.alembic.upgrade()
    print("ALEMBIC_TEST upgraded alembic")
    print("ALEMBIC_TEST comparing metadata after upgrade")
    assert len(ext.alembic.compare_metadata()) == 0
    print("ALEMBIC_TEST compared metadata after upgrade")

    # Try to upgrade and downgrade
    print("ALEMBIC_TEST stamping alembic")
    ext.alembic.stamp()
    print("ALEMBIC_TEST stamped alembic")
    print("ALEMBIC_TEST downgrading alembic")
    ext.alembic.downgrade(target="96e796392533")
    print("ALEMBIC_TEST downgraded alembic")
    print("ALEMBIC_TEST upgrading alembic")
    ext.alembic.upgrade()
    print("ALEMBIC_TEST upgraded alembic")
    print("ALEMBIC_TEST comparing metadata after downgrade/upgrade")
    assert len(ext.alembic.compare_metadata()) == 0
    print("ALEMBIC_TEST compared metadata after downgrade/upgrade")

    print("ALEMBIC_TEST dropping alembic version table at the end")
    drop_alembic_version_table()
    print("ALEMBIC_TEST dropped alembic version table at the end")
    print("ALEMBIC_TEST finished")
