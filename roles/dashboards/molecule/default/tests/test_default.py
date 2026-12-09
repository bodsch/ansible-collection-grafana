from __future__ import annotations, unicode_literals

import os

import pytest
from packaging.version import Version
import testinfra.utils.ansible_runner
from helper.molecule import get_vars, infra_hosts, local_facts

testinfra_hosts = infra_hosts(host_name="instance")

# --- tests -----------------------------------------------------------------


@pytest.mark.parametrize("dirs", [
    "/var/lib/grafana/dashboards"
])
def test_directories(host, dirs):
    d = host.file(dirs)
    assert d.is_directory
    assert d.group == "grafana"
    assert d.mode == 0o750
