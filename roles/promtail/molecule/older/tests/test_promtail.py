# coding: utf-8
from __future__ import annotations, unicode_literals

import os
import pytest

import testinfra.utils.ansible_runner
from helper.molecule import get_vars, infra_hosts, local_facts

testinfra_hosts = infra_hosts(host_name="instance")

# --- tests -----------------------------------------------------------------


def test_package(host, get_vars):
    """
    """
    version = local_facts(host=host, fact="promtail").get("version")

    install_dir = get_vars.get("promtail_install_path")
    defaults_dir = get_vars.get("promtail_defaults_directory")
    config_dir = get_vars.get("promtail_config_dir")

    if 'latest' in install_dir:
        install_dir = install_dir.replace('latest', version)

    files = []
    files.append("/usr/bin/promtail")

    if install_dir:
        files.append(f"{install_dir}/promtail")
    if defaults_dir:
        files.append(f"{defaults_dir}/promtail")
    if config_dir:
        files.append(f"{config_dir}/promtail.yml")

    print(files)

    packages = get_vars.get("promtail_packages")
    install_path = get_vars.get("promtail_install_path")

    for pack in packages:
        f = host.file(f"{install_path}/{pack}")
        assert f.exists
        assert f.is_file


@pytest.mark.parametrize("dirs", [
    "/etc/promtail",
])
def test_directories(host, dirs):
    d = host.file(dirs)
    assert d.is_directory
    assert d.exists


@pytest.mark.parametrize("files", [
    "/etc/promtail/promtail.yml"
])
def test_files(host, files):
    f = host.file(files)
    assert f.exists
    assert f.is_file


def test_user(host):
    assert host.group("promtail").exists
    assert host.user("promtail").exists
    assert "promtail" in host.user("promtail").groups
    assert host.user("promtail").home == "/nonexistent"


def test_service(host, get_vars):
    service = host.service("promtail")
    assert service.is_enabled
    assert service.is_running


def test_open_port(host, get_vars):
    for i in host.socket.get_listening_sockets():
        print(i)

    server = get_vars.get("promtail_server")
    listen_address = None

    print(server)

    if isinstance(server, dict):
        listen = server.get("http", {}).get("listen", {})

        listen_address = listen.get("address", "127.0.0.1")
        listen_port = listen.get("port", 9080)

        listen_address = f"{listen_address}:{listen_port}"

    if not listen_address:
        listen_address = "127.0.0.1:9080"

    service = host.socket(f"tcp://{listen_address}")
    assert service.is_listening
