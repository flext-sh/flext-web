"""Unit tests for flext_web.__version__ module.

Tests the FlextWebVersion class methods and module-level exports
following the canonical FlextVersion test pattern from flext-core.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from packaging.version import Version

import flext_web
import tests


class TestsFlextWebVersion:
    """Test suite for FlextWebVersion class."""

    @staticmethod
    def test_class_version_string() -> None:
        """The MRO-derived class version is a semantic version string."""
        version = flext_web.FlextWebVersion.__version__
        tests.tm.that(version, is_=str, none=False, empty=False)
        tests.tm.that(
            version,
            match="^\\d+\\.\\d+\\.\\d+",
            msg="Version must match semantic versioning",
        )

    @staticmethod
    def test_class_version_info() -> None:
        """The MRO-derived class version info is a three-integer release tuple."""
        version_info = flext_web.FlextWebVersion.__version_info__
        tests.tm.that(version_info, is_=tuple, none=False, empty=False, len=3)
        tests.tm.that(
            version_info[0],
            is_=int,
            gt=-1,
            msg="Major version must be non-negative integer",
        )

    @staticmethod
    def test_class_package_metadata() -> None:
        """The version facade publishes every package metadata field."""
        info = {
            "name": flext_web.FlextWebVersion.__title__,
            "version": flext_web.FlextWebVersion.__version__,
            "description": flext_web.FlextWebVersion.__description__,
            "author": flext_web.FlextWebVersion.__author__,
            "author_email": flext_web.FlextWebVersion.__author_email__,
            "license": flext_web.FlextWebVersion.__license__,
            "url": flext_web.FlextWebVersion.__url__,
        }
        tests.tm.that(info, is_=dict, none=False, empty=False)
        required_keys = [
            "name",
            "version",
            "description",
            "author",
            "author_email",
            "license",
            "url",
        ]
        tests.tm.that(
            info,
            has=required_keys,
            msg="Package info must contain all required keys",
        )
        for key in required_keys:
            tests.tm.that(
                info[key],
                is_=str,
                none=False,
                msg=f"Key {key} must be non-empty string",
            )

    @staticmethod
    def test_version_format() -> None:
        """The exported version info matches the PEP 440 release triple."""
        tests.tm.that(
            flext_web.__version_info__, eq=Version(flext_web.__version__).release
        )

    @staticmethod
    def test_module_level_exports() -> None:
        """Test module-level version exports are consistent with class."""
        tests.tm.that(
            flext_web.__version__,
            is_=str,
            none=False,
            empty=False,
            match="^\\d+\\.\\d+\\.\\d+",
        )
        tests.tm.that(
            flext_web.__version_info__, is_=tuple, none=False, empty=False, len=3
        )
        tests.tm.that(
            flext_web.__version__,
            eq=flext_web.FlextWebVersion.__version__,
            msg="Module export must match the version facade",
        )
        tests.tm.that(
            flext_web.__version_info__,
            eq=flext_web.FlextWebVersion.__version_info__,
            msg="Module export must match the version facade",
        )

    @staticmethod
    def test_metadata_constants() -> None:
        """Test that metadata constants are properly defined."""
        tests.tm.that(flext_web.__title__, is_=str)
        tests.tm.that(flext_web.__description__, is_=str)
        tests.tm.that(flext_web.__author__, is_=str)
        tests.tm.that(flext_web.__author_email__, is_=str)
        tests.tm.that(flext_web.__license__, is_=str)
        tests.tm.that(flext_web.__url__, is_=str)
        tests.tm.that(flext_web.__title__, empty=False)
        tests.tm.that(flext_web.__description__, empty=False)
        tests.tm.that(flext_web.__license__, is_=str)
        if flext_web.__url__:
            tests.tm.ok(
                "://" in flext_web.__url__ or flext_web.__url__.startswith("http")
            )
