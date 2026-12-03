# coding: utf-8
from __future__ import annotations, unicode_literals

import os

import pytest
from packaging.version import Version
import testinfra.utils.ansible_runner
from helper.molecule import get_vars, infra_hosts, local_facts

testinfra_hosts = infra_hosts(host_name="instance")

# --- tests -----------------------------------------------------------------


def test_package(host, get_vars):
    """
    """
    packages = get_vars.get("loki_packages")
    install_path = get_vars.get("loki_install_path")

    for pack in packages:
        _file = "{}/{}".format(install_path, pack)
        print(_file)
        f = host.file(_file)
        assert f.exists
        assert f.is_file


@pytest.mark.parametrize("dirs", [
    "/etc/loki",
])
def test_directories(host, dirs):
    d = host.file(dirs)
    assert d.is_directory
    assert d.exists


@pytest.mark.parametrize("files", [
    "/etc/loki/loki.yml"
])
def test_files(host, files):
    f = host.file(files)
    assert f.exists
    assert f.is_file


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

    service = host.socket("tcp://{0}:{1}".format(address, port))
    assert service.is_listening
