from __future__ import annotations, unicode_literals

import os

import pytest
from packaging.version import Version
import testinfra.utils.ansible_runner
from helper.molecule import get_vars, infra_hosts, local_facts

testinfra_hosts = infra_hosts(host_name="instance")

# --- tests -----------------------------------------------------------------


@pytest.mark.parametrize("dirs", [
    "/var/lib/grafana/dashboards/backend",
    "/var/lib/grafana/dashboards/frontend",
    "/var/lib/grafana/dashboards/delivery",
    "/var/lib/grafana/dashboards/licenses",
    "/var/lib/grafana/dashboards/dba-backend",
    "/var/lib/grafana/dashboards/dba-frontend",
    "/var/lib/grafana/dashboards/overviews",
])
def test_directories(host, dirs):
    d = host.file(dirs)
    assert d.is_directory
    assert d.group == "grafana"
    assert d.mode == 0o755


@pytest.mark.parametrize("files", [
    "/etc/grafana/provisioning/dashboards/backend.yml",
    "/etc/grafana/provisioning/dashboards/frontend.yml",
    "/etc/grafana/provisioning/dashboards/delivery.yml",
    "/etc/grafana/provisioning/dashboards/licenses.yml",
    "/etc/grafana/provisioning/dashboards/dba-backend.yml",
    "/etc/grafana/provisioning/dashboards/dba-frontend.yml",
    "/etc/grafana/provisioning/dashboards/overviews.yml",
])
def test_files(host, files):
    f = host.file(files)

    # print(
    #    host.ansible("file", "path=/etc/grafana/provisioning/dashboards/overviews.yml")
    # )

    assert f.is_file
    assert f.group == "grafana"
    assert f.mode == 0o644
