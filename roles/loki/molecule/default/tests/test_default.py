# coding: utf-8
from __future__ import annotations, unicode_literals

import os

import pytest
from packaging.version import Version
import testinfra.utils.ansible_runner
from helper.molecule import get_vars, infra_hosts, local_facts

testinfra_hosts = infra_hosts(host_name="instance")

# --- tests -----------------------------------------------------------------


def test_files(host, get_vars):
    """
    """
    version = local_facts(host=host, fact="loki").get("version")

    install_dir = get_vars.get("loki_install_path")
    defaults_dir = get_vars.get("loki_defaults_directory")
    config_dir = get_vars.get("loki_config_dir")

    if 'latest' in install_dir:
        install_dir = install_dir.replace('latest', version)

    files = []
    files.append("/usr/bin/loki")

    if install_dir:
        files.append(f"{install_dir}/loki")
    if defaults_dir:
        files.append(f"{defaults_dir}/loki")
    if config_dir:
        files.append(f"{config_dir}/loki.yml")

    print(files)

    for _file in files:
        f = host.file(_file)
        assert f.is_file


@pytest.mark.parametrize("dirs", [
    "/etc/loki",
])
def test_directories(host, dirs):
    d = host.file(dirs)
    assert d.is_directory


def test_user(host):
    assert host.group("loki").exists
    assert host.user("loki").exists
    assert "loki" in host.user("loki").groups
    assert host.user("loki").home == "/nonexistent"


def test_service(host, get_vars):
    service = host.service("loki")
    assert service.is_enabled
    assert service.is_running


def test_open_port(host, get_vars):
    for i in host.socket.get_listening_sockets():
        print(i)

    loki_server = get_vars.get("loki_config_server")

    address = loki_server.get("http_listen_address")
    port = loki_server.get("http_listen_port")

    service = host.socket(f"tcp://{address}:{port}")
    assert service.is_listening
